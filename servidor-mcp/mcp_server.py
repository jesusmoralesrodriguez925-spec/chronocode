import os
import subprocess
from pathlib import Path

from mcp.server.fastmcp import FastMCP

MODO = os.getenv("CHRONO_MODO", "seguro")  # "seguro" (simula todo) o "local" (ejecuta en tu PC)
RAIZ = Path(os.getenv("CHRONO_RAIZ", str(Path.home()))).resolve()

mcp = FastMCP("ChronoCode")


def _dentro_de_raiz(ruta):
    """Solo permite rutas dentro de la carpeta de trabajo (RAIZ)."""
    destino = (RAIZ / ruta).resolve()
    if RAIZ != destino and RAIZ not in destino.parents:
        raise ValueError("Ruta fuera de la carpeta de trabajo.")
    return destino


def _simulado(accion):
    return f"[simulado, modo seguro] {accion}. No se ejecutó nada en el servidor."


# ---------------- Lectura (siempre permitida) ----------------
@mcp.tool()
def leer_archivo(ruta: str) -> str:
    """Lee un archivo de texto dentro de la carpeta de trabajo."""
    try:
        return _dentro_de_raiz(ruta).read_text(encoding="utf-8", errors="replace")[:16000]
    except (OSError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def listar_directorio(ruta: str = ".") -> str:
    """Lista los archivos y carpetas dentro de la carpeta de trabajo."""
    try:
        carpeta = _dentro_de_raiz(ruta)
        return "\n".join(sorted(
            ("[DIR] " if p.is_dir() else "[FILE] ") + p.name for p in carpeta.iterdir()))
    except (OSError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def buscar_texto(texto: str, ruta: str = ".") -> str:
    """Busca un texto dentro de los archivos .py y .md de la carpeta de trabajo."""
    try:
        carpeta = _dentro_de_raiz(ruta)
    except ValueError as e:
        return f"ERROR: {e}"
    coincidencias = []
    for archivo in carpeta.rglob("*"):
        if archivo.suffix in (".py", ".md") and archivo.is_file():
            try:
                for n, linea in enumerate(archivo.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if texto.lower() in linea.lower():
                        coincidencias.append(f"{archivo.relative_to(RAIZ)}:{n}: {linea.strip()[:120]}")
                        if len(coincidencias) >= 100:
                            return "\n".join(coincidencias)
            except OSError:
                continue
    return "\n".join(coincidencias) or "Sin coincidencias."


# ---------------- Escritura y ejecución (confirmación en modo local) ----------------
@mcp.tool()
def proponer_escritura(ruta: str, contenido: str) -> str:
    """Propone escribir un archivo. En modo local NO escribe: devuelve la propuesta para que la apruebes."""
    try:
        destino = _dentro_de_raiz(ruta)
    except ValueError as e:
        return f"ERROR: {e}"
    if MODO != "local":
        return _simulado(f"escribir {ruta} ({len(contenido)} caracteres)")
    return (f"PROPUESTA: escribir {destino} con {len(contenido)} caracteres. "
            "Para aplicarla, usa la herramienta aplicar_escritura con la misma ruta y contenido.")


@mcp.tool()
def aplicar_escritura(ruta: str, contenido: str) -> str:
    """Escribe el archivo. Solo funciona en modo local y después de proponer_escritura."""
    try:
        destino = _dentro_de_raiz(ruta)
    except ValueError as e:
        return f"ERROR: {e}"
    if MODO != "local":
        return _simulado(f"escribir {ruta}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(contenido, encoding="utf-8")
    return f"OK: {ruta} escrito."


@mcp.tool()
def proponer_comando(comando: str) -> str:
    """Propone un comando de terminal. En modo local NO lo ejecuta: devuelve la propuesta."""
    if MODO != "local":
        return _simulado(f"ejecutar: {comando}")
    return f"PROPUESTA: ejecutar `{comando}`. Para ejecutarlo, usa ejecutar_comando con el mismo texto."


@mcp.tool()
def ejecutar_comando(comando: str) -> str:
    """Ejecuta un comando en la carpeta de trabajo. Solo en modo local y tras proponer_comando."""
    if MODO != "local":
        return _simulado(f"ejecutar: {comando}")
    bloqueados = ("rm -rf /", "mkfs", "shutdown", "reboot", ":(){", "dd if=")
    if any(b in comando for b in bloqueados):
        return "BLOQUEADO: comando peligroso."
    r = subprocess.run(comando, shell=True, cwd=RAIZ, capture_output=True, text=True, timeout=120)
    return ((r.stdout + r.stderr).strip() or "(sin salida)")[:16000]


@mcp.tool()
def estado_proyecto() -> str:
    """Resumen del proyecto: archivos principales de la carpeta de trabajo."""
    archivos = [p.name for p in RAIZ.iterdir()][:50] if RAIZ.is_dir() else []
    return f"Carpeta: {RAIZ}\nModo: {MODO}\nArchivos: {', '.join(archivos) or '(ninguno)'}"


if __name__ == "__main__":
    import sys
    import traceback
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "sse":
            import uvicorn
            puerto = int(os.getenv("PORT", "10000"))
            print(f"[chronocode] Arrancando SSE en 0.0.0.0:{puerto}", flush=True)
            app = mcp.sse_app()
            uvicorn.run(app, host="0.0.0.0", port=puerto, log_level="info")
        else:
            mcp.run()
    except Exception:
        print("[chronocode] ERROR AL ARRANCAR:", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        sys.exit(1)
