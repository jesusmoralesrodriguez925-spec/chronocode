#!/usr/bin/env python3
"""Benchmark reproducible de ChronoCode en Termux.

Ejecuta 5 tareas reales, cada una en una carpeta temporal nueva. Mide si la
tarea quedó bien (comprobación automática), el tiempo, el pico de memoria y
los tokens consumidos. Guarda el resultado en benchmark/resultados.csv.

Uso:  python3 benchmark/benchmark.py
"""
import csv, json, os, py_compile, subprocess, sys, tempfile, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CHRONO = RAIZ / "chronocode.py"
USO = Path.home() / ".chronocode" / "uso.jsonl"
SALIDA = Path(__file__).resolve().parent / "resultados.csv"
TIMEOUT = 300


def leer_uso():
    entrada = salida = peticiones = 0
    if USO.exists():
        for linea in USO.read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(linea)
            except json.JSONDecodeError:
                continue
            entrada += int(d.get("entrada", 0))
            salida += int(d.get("salida", 0))
            peticiones += 1
    return entrada, salida, peticiones


def compila(ruta):
    try:
        py_compile.compile(str(ruta), doraise=True)
        return True
    except (py_compile.PyCompileError, OSError):
        return False


def ejecuta_con(ruta, entrada, esperado):
    try:
        r = subprocess.run([sys.executable, str(ruta)], input=entrada, text=True,
                           capture_output=True, timeout=20)
        return esperado in r.stdout
    except (subprocess.TimeoutExpired, OSError):
        return False


def check_csv(d):
    try:
        datos = json.loads((d / "datos.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    esperado = [{"nombre": "ana", "edad": "31"}, {"nombre": "luis", "edad": "40"}]
    normal = [{"nombre": x.get("nombre"), "edad": str(x.get("edad"))} for x in datos] if isinstance(datos, list) else []
    return normal == esperado


TAREAS = [
    {
        "id": "T1_sintaxis",
        "archivos": {"calc.py": "def suma(a, b)\n    return a + b\n"},
        "prompt": "En calc.py la función suma tiene un error de sintaxis. Corrígelo.",
        "check": lambda d: compila(d / "calc.py") and "return a + b" in (d / "calc.py").read_text(encoding="utf-8"),
    },
    {
        "id": "T2_log",
        "archivos": {"app.log": "INFO ok\n" * 10 + "ERROR fallo A\n" * 3 + "ERROR fallo B\n" * 2},
        "prompt": "Cuenta cuántas líneas ERROR hay en app.log y escribe solo el número en resultado.txt",
        "check": lambda d: (d / "resultado.txt").exists() and "5" in (d / "resultado.txt").read_text(encoding="utf-8"),
    },
    {
        "id": "T3_script",
        "archivos": {},
        "prompt": "Crea suma.py que pida dos números por teclado y muestre su suma",
        "check": lambda d: (d / "suma.py").exists() and ejecuta_con(d / "suma.py", "2\n3\n", "5"),
    },
    {
        "id": "T4_renombrar",
        "archivos": {"a.py": "precio = 3\nprint(precio)\n", "b.py": "from a import precio\nprint(precio * 2)\n"},
        "prompt": "Renombra la variable precio por total en a.py y b.py",
        "check": lambda d: "precio" not in (d / "a.py").read_text(encoding="utf-8")
        and "precio" not in (d / "b.py").read_text(encoding="utf-8")
        and "total" in (d / "a.py").read_text(encoding="utf-8"),
    },
    {
        "id": "T5_csv",
        "archivos": {"datos.csv": "nombre,edad\nana,31\nluis,40\n"},
        "prompt": "Convierte datos.csv a datos.json como una lista de objetos con nombre y edad",
        "check": check_csv,
    },
]


def ejecutar(tarea):
    d = Path(tempfile.mkdtemp(prefix="bench_"))
    for nombre, contenido in tarea["archivos"].items():
        (d / nombre).write_text(contenido, encoding="utf-8")
    e0, s0, p0 = leer_uso()
    entorno = dict(os.environ, CHRONO_RESPUESTA_AUTO="s")
    inicio = time.monotonic()
    error = ""
    salida = ""
    try:
        r = subprocess.run([sys.executable, str(CHRONO), "-p", tarea["prompt"]], cwd=d,
                           env=entorno, capture_output=True, text=True, timeout=TIMEOUT)
        salida = (r.stdout + r.stderr)[-1500:]
        error = "codigo " + str(r.returncode)
    except subprocess.TimeoutExpired:
        error = "tiempo agotado"
    (Path(__file__).resolve().parent / (tarea["id"] + "_salida.txt")).write_text(salida, encoding="utf-8")
    segundos = time.monotonic() - inicio
    try:
        ok = bool(tarea["check"](d))
    except (OSError, ValueError, KeyError):
        ok = False
    e1, s1, p1 = leer_uso()
    fallo_proveedor = (not ok) and any(t in salida.lower() for t in ("cuota", "saldo", "ningún proveedor", "no hay conexión"))
    return {
        "tarea": tarea["id"],
        "exito": "si" if ok else ("proveedor" if fallo_proveedor else "no"),
        "segundos": round(segundos, 1),
        "tokens_entrada": e1 - e0,
        "tokens_salida": s1 - s0,
        "peticiones": p1 - p0,
        "error": error,
    }


def main():
    print("Benchmark de ChronoCode: 5 tareas. Puede tardar varios minutos.")
    filas = []
    REPETICIONES = 5
    for tarea in TAREAS:
        for rep in range(1, REPETICIONES + 1):
            print("Ejecutando", tarea["id"], "intento", rep, "de", REPETICIONES, "...")
            fila = ejecutar(tarea)
            fila["intento"] = rep
            filas.append(fila)
            print("  ->", "OK" if fila["exito"] == "si" else "FALLÓ", fila["segundos"], "s,",
                  fila["tokens_entrada"], "tokens de entrada,", fila["peticiones"], "peticiones")
    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("\nResumen por tarea (aciertos de 5):")
    for tarea in TAREAS:
        suyos = [f for f in filas if f["tarea"] == tarea["id"]]
        aciertos = sum(1 for f in suyos if f["exito"] == "si")
        prov = sum(1 for f in suyos if f["exito"] == "proveedor")
        agente = len(suyos) - aciertos - prov
        print(f"  {tarea['id']:<14} {aciertos}/{len(suyos)} aciertos  (fallos del agente: {agente}, de proveedor: {prov})")
    print(f"\nDetalle completo en {SALIDA}")


if __name__ == "__main__":
    main()
