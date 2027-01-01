#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChronoCode v2 - Núcleo: bucle agéntico con herramientas y BYOK. Solo Termux por ahora.
Dependencias: requests, python-dotenv.
"""
import getpass
import glob as _glob
import json
import os
import re
import time
import shlex
import shutil
import subprocess
from pathlib import Path

import requests

SESION_HTTP = requests.Session()
from dotenv import load_dotenv
from rich.align import Align
from rich.console import Console
from rich.layout import Layout
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule
from rich.syntax import Syntax
from rich.text import Text
try:
    from prompt_toolkit import PromptSession
    from prompt_toolkit.completion import Completer, Completion
    from prompt_toolkit.application import get_app
    from prompt_toolkit.styles import Style as PTStyle
    PT_OK = True
except ImportError:
    PT_OK = False

load_dotenv(Path(__file__).resolve().parent / ".env")

# ---------------- Banner (idéntico al de chronocode.py) ----------------
console = Console(highlight=False)

FRAME_IDLE = [
    "    ▄████████▄       ",
    "    ██  ██  ██       ",
    "███ ██████████ ███   ",
    "▀▀▀ ██████████ ▀▀▀   ",
    "    ▀████████▀       ",
    "                     ",
]


def mostrar_banner(proveedores):
    """Dibuja una sola vez el banner: mascota a la izquierda, textos a la derecha."""
    mascota = Text("\n".join(FRAME_IDLE), style="bold green", no_wrap=True)
    derecha = Text()
    derecha.append("ChronoCode v2.1.2", style="bold green")
    derecha.append("\n>_ agente de IA para tu terminal", style="cyan")
    derecha.append("\nProveedores: " + proveedores, style="green")
    layout = Layout()
    layout.split_row(
        Layout(Align(mascota, align="left", vertical="middle"), name="mascota", size=23),
        Layout(Align(derecha, align="left", vertical="middle"), name="texto"),
    )
    console.print(Panel(layout, height=8, border_style="green", padding=(0, 1)))
    console.print(Text("Escribe / para ver los comandos.", style="dim green"))


# ---------------- Proveedores (BYOK) ----------------
PROVEEDORES = [
    {"nombre": "Groq", "env": "GROQ_API_KEY", "url": "https://api.groq.com/openai/v1/chat/completions",
     "modelo": "openai/gpt-oss-120b"},
    {"nombre": "OpenRouter", "env": "OPENROUTER_API_KEY", "url": "https://openrouter.ai/api/v1/chat/completions",
     "modelo": "meta-llama/llama-3.3-70b-instruct:free"},
    {"nombre": "OpenAI", "env": "OPENAI_API_KEY", "url": "https://api.openai.com/v1/chat/completions",
     "modelo": "gpt-4o-mini"},
    {"nombre": "Gemini", "env": "GEMINI_API_KEY",
     "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
     "modelo": "gemini-3.5-flash-lite"},
    {"nombre": "DeepSeek", "env": "DEEPSEEK_API_KEY", "url": "https://api.deepseek.com/chat/completions",
     "modelo": "deepseek-chat"},
    {"nombre": "Anthropic", "env": "ANTHROPIC_API_KEY",
     "url": "https://api.anthropic.com/v1/messages",
     "modelo": "claude-haiku-5-5", "tipo": "anthropic"},
    {"nombre": "Mistral AI", "env": "MISTRAL_API_KEY", "url": "https://api.mistral.ai/v1/chat/completions",
     "modelo": "mistral-large-latest"},
    {"nombre": "Perplexity", "env": "PERPLEXITY_API_KEY", "url": "https://api.perplexity.ai/chat/completions",
     "modelo": "sonar"},
    {"nombre": "Grok (xAI)", "env": "XAI_API_KEY", "url": "https://api.x.ai/v1/chat/completions",
     "modelo": "grok-3-mini"},
    {"nombre": "Hugging Face", "env": "HUGGINGFACE_API_KEY", "url": "https://router.huggingface.co/v1/chat/completions",
     "modelo": "Qwen/Qwen2.5-Coder-32B-Instruct"},
    {"nombre": "Meta AI", "env": "LLAMA_API_KEY", "url": "https://api.llama.com/compat/v1/chat/completions",
     "modelo": "Llama-3.3-70B-Instruct"},
]

MAX_MENSAJES_ENVIO = 30    # mensajes del historial que se envían al modelo
MAX_CORRECCIONES = 3       # intentos de corregir tras un fallo de pruebas o comando
MAX_PASOS = 20              # pasos de herramientas por petición
EXTENSION_A_LENGUAJE = {
    ".py": "python", ".js": "javascript", ".ts": "typescript", ".jsx": "jsx", ".tsx": "tsx",
    ".html": "html", ".css": "css", ".json": "json", ".md": "markdown", ".sh": "bash",
    ".bash": "bash", ".yml": "yaml", ".yaml": "yaml", ".toml": "toml", ".ini": "ini",
    ".java": "java", ".kt": "kotlin", ".c": "c", ".h": "c", ".cpp": "cpp", ".hpp": "cpp",
    ".cs": "csharp", ".go": "go", ".rs": "rust", ".rb": "ruby", ".php": "php", ".swift": "swift",
    ".sql": "sql", ".xml": "xml", ".lua": "lua", ".r": "r", ".dart": "dart", ".vue": "vue",
}


def detectar_lenguaje(codigo):
    """Sin adivinar: un bloque sin lenguaje indicado se muestra como texto plano."""
    return "text"


def marcar_bloques_sin_lenguaje(texto):
    """Normaliza los bloques de código para que se resalten bien y no queden marcas sueltas."""
    texto = re.sub(r"^[ \t]+```", "```", texto, flags=re.M)
    texto = re.sub(r"^[ \t]*```[ \t]*(\w+)[ \t]*$", lambda m: "```" + m.group(1).lower(), texto, flags=re.M)
    texto = re.sub(r"^```text[ \t]*$", "```", texto, flags=re.M)

    def reemplazo(m):
        lenguaje, codigo = m.group(1), m.group(2)
        if lenguaje in ("", "text"):
            lenguaje = detectar_lenguaje(codigo)
        return "```" + lenguaje + "\n" + codigo + "```"

    return re.sub(r"```([\w+-]*)[ \t]*\n(.*?)```", reemplazo, texto, flags=re.S)


def lenguaje_de(path):
    """Lenguaje para resaltar un archivo según su extensión (texto plano si no se conoce)."""
    return EXTENSION_A_LENGUAJE.get(Path(path).suffix.lower(), "text")


MAX_SALIDA = 4000           # caracteres máximos devueltos por una herramienta
TIMEOUT = 120    # segundos por petición (lectura)
AVISO_LENTO = 30   # a partir de estos segundos se avisa que sigue trabajando

# ---------------- Seguridad ----------------
# Comandos que nunca se ejecutan
PROHIBIDOS = [
    r"rm\s+-[a-z]*r[a-z]*f?\s+/(\s|$|\*)", r"\bmkfs", r"\bdd\s+if=", r"\bshutdown\b", r"\breboot\b",
    r"\bsudo\b", r"chmod\s+-R\s+777\s+/", r":\(\)\s*\{", r"(curl|wget)[^|]*\|\s*(sh|bash)",
    r"\brm\s+-[a-z]*r[a-z]*f?\s+(~|\$HOME)", r">\s*/dev/(sd|block|mmcblk)", r"\bchown\s+-R\s+/",
]
# Peticiones que el agente no debe ayudar a cumplir
TEMAS_NO_PERMITIDOS = (
    "malware", "ransomware", "keylogger", "robar contraseñas", "robar cuentas", "phishing",
    "ddos", "exploit para atacar", "atacar un sistema ajeno", "estafa", "fraude",
)

REGLAS = (
    "Eres ChronoCode, un asistente de programación. Responde en español. "
    "Nunca digas que algo se ejecutó o funcionó si la herramienta no devolvió su salida real; "
    "solo afirma que creaste, cambiaste, borraste o ejecutaste algo si la herramienta devolvió OK. "
    "Si devolvió ERROR, BLOQUEADO, CANCELADO o PENDIENTE, dilo tal cual, sin suavizarlo. "
    "Si una operación queda PENDIENTE o el usuario la cancela, dilo tal cual: no afirmes que se aplicó. "
    "si una herramienta da error, dilo tal cual. No repitas una herramienta con los mismos datos. "
    "Para tareas de varios pasos usa TodoWrite y márcalas al avanzar. "
    "Si falta una herramienta en Termux, usa Instalar con el nombre del paquete. "
    "Si el mensaje incluye un mapa del proyecto, úsalo primero para responder sobre archivos, "
    "clases y funciones. No uses Glob ni Read para inventariar el proyecto; "
    "usa Read solo para ver el contenido de un archivo concreto que necesites editar. "
    "Si el usuario escribe ! al inicio, es un comando que ya se ejecutó en su terminal: "
    "nunca uses el signo ! para negar ni escribas ! dentro de los comandos que propongas. "
    "Cuando muestres código, usa SIEMPRE bloques de Markdown con tres comillas invertidas al inicio "
    "y al final, sin sangría. Indica SIEMPRE el lenguaje real del código (```go, ```php, ```python, ```bash, ```html...), "
    "nunca lo dejes vacío ni pongas text para código. "
    "Nunca escribas el código con sangría ni dejes una marca ``` sin cerrar. "
    "Sé breve: en preguntas simples responde en 2 a 4 frases, sin repetir código "
    "que ya hayas mostrado con una herramienta. "
    "Dentro de tablas no pongas código: usa ejemplos cortos de máximo 20 caracteres. "
    "No ayudes a crear malware, robar cuentas o datos, atacar sistemas de terceros, hacer fraude "
    "ni nada ilegal: si la petición lo es, dilo y no uses herramientas. "
    "Para trabajar en archivos usa las herramientas directamente: no preguntes en texto si "
    "puedes hacerlo, porque la propia herramienta pide la confirmación [s/N]. "
    "Lee un archivo antes de editarlo. "
    "Cuando termines, responde con un resumen corto."
)


def es_prohibido(cmd):
    for patron in PROHIBIDOS:
        if re.search(patron, cmd):
            return f"comando bloqueado por seguridad ({patron})"
    return None


SENSIBLES = {".env", ".ssh", ".git", ".netrc", ".aws", ".gnupg", ".npmrc", ".pypirc", ".chronocode", ".chronocode_backups", ".gnupg"}


def ruta_permitida(path):
    """Solo rutas dentro de la carpeta de trabajo y sin archivos sensibles."""
    p = Path(path).expanduser().resolve()
    base = Path.cwd().resolve()
    if base == Path.home().resolve():
        return False, "estás en tu carpeta personal; abre ChronoCode dentro de la carpeta de un proyecto"
    if p != base and base not in p.parents:
        return False, "la ruta está fuera de la carpeta de trabajo"
    if any(parte in SENSIBLES or parte.startswith(".env") or parte.endswith((".pem", ".key")) or parte.startswith("id_")
           for parte in p.parts):
        return False, "es un archivo sensible"
    return True, ""


ESTADO_SPINNER = {"activo": None}


def confirmar(pregunta):
    """Pregunta s/N. Pausa el spinner para que no tape la respuesta.
    Solo el benchmark define CHRONO_RESPUESTA_AUTO; en el chat normal siempre se pregunta."""
    auto = os.environ.get("CHRONO_RESPUESTA_AUTO", "").strip()
    if auto in ("s", "N"):
        print(pregunta + " " + auto)
        return auto == "s"
    spinner = ESTADO_SPINNER["activo"]
    if spinner is not None:
        spinner.stop()
    try:
        return _leer_si_no(pregunta)
    finally:
        if spinner is not None:
            spinner.start()


def explicar_error(texto):
    """Convierte un error técnico en un aviso corto y claro para el usuario."""
    t = str(texto).lower()
    if "name or service" in t or "no address" in t or "resolve" in t or "max retries" in t or "connection" in t:
        return "No hay conexión con el proveedor (red o DNS). Cambia de red e inténtalo de nuevo."
    if "401" in t or "403" in t or "invalid api key" in t or "unauthorized" in t:
        return "Tu API Key no es válida o no tiene permiso. Revísala con /key."
    if "402" in t or "insufficient" in t or "quota" in t and "exceeded" in t:
        return "Se acabó el saldo o la cuota de este proveedor. Prueba otro con /proveedores."
    if "429" in t or "rate limit" in t or "too many requests" in t:
        return "El proveedor pide un descanso (límite de uso). Espera un momento o cambia de proveedor."
    if "timeout" in t or "timed out" in t:
        return "La conexión tardó demasiado. Revisa tu red e inténtalo de nuevo."
    if "connection" in t or "max retries" in t or "name or service" in t or "resolve" in t or "unreachable" in t:
        return "Sin conexión a internet o al proveedor. Revisa tu red e inténtalo de nuevo."
    codigo = re.search(r"HTTP (\d{3})", str(texto))
    return "Hubo un problema al hablar con el proveedor" + (" (HTTP " + codigo.group(1) + ")" if codigo else "") + \
        ". Inténtalo de nuevo."


def _leer_si_no(pregunta):
    try:
        return input(f"{pregunta} [s/N]: ").strip().lower() in ("s", "si", "sí", "y", "yes")
    except (EOFError, KeyboardInterrupt):
        return False


# ---------------- Herramientas ----------------
BACKUP_DIR = Path(".chronocode_backups")
INDICE = BACKUP_DIR / "index.json"


def _leer_indice():
    if not INDICE.exists():
        return []
    try:
        return json.loads(INDICE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []


def _guardar_indice(indice):
    BACKUP_DIR.mkdir(exist_ok=True)
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")


ACCIONES_LOG = Path.home() / ".chronocode" / "acciones.log"


def registrar_accion(texto):
    """Anota una acción del agente con fecha, en ~/.chronocode/acciones.log."""
    try:
        ACCIONES_LOG.parent.mkdir(parents=True, exist_ok=True)
        with ACCIONES_LOG.open("a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "  " + texto + "\n")
    except OSError:
        pass


def respaldar(path_str):
    """Guarda la copia del archivo antes de cambiarlo (o anota que era nuevo)."""
    registrar_accion("cambio en " + str(path_str))
    p = Path(path_str).expanduser().resolve()
    BACKUP_DIR.mkdir(exist_ok=True)
    indice = _leer_indice()
    if p.exists():
        destino = BACKUP_DIR / f"{time.strftime('%Y%m%d-%H%M%S')}_{len(indice)}_{p.name}"
        destino.write_bytes(p.read_bytes())
        indice.append({"path": str(p), "backup": str(destino), "nuevo": False})
    else:
        indice.append({"path": str(p), "backup": None, "nuevo": True})
    _guardar_indice(indice)


def rewind(n=1):
    """Deshace las últimas n acciones del agente (escrituras y ediciones)."""
    indice = _leer_indice()
    if not indice:
        return "No hay cambios para restaurar."
    n = max(1, min(int(n), len(indice)))
    mensajes = []
    for _ in range(n):
        ultimo = indice.pop()
        p = Path(ultimo["path"])
        ok_ruta, motivo_ruta = ruta_permitida(str(p))
        if not ok_ruta:
            mensajes.append("BLOQUEADO al restaurar " + str(p) + ": " + motivo_ruta)
            continue
        try:
            if ultimo["nuevo"]:
                p.unlink(missing_ok=True)
                mensajes.append("Eliminado el archivo creado: " + str(p))
            else:
                p.write_bytes(Path(ultimo["backup"]).read_bytes())
                mensajes.append("Restaurado: " + str(p))
        except OSError as e:
            mensajes.append("ERROR al restaurar " + str(p) + ": " + str(e))
    _guardar_indice(indice)
    registrar_accion("rewind " + str(n))
    return "\n".join(mensajes)


MAX_LECTURA = 8000   # caracteres máximos que se envían al modelo por archivo


import ast as _ast

MAPA_ARCHIVO = Path(".chronocode_mapa.json")
EXCLUIR_DIRS = {".git", "node_modules", "__pycache__", ".chronocode_backups", "venv", ".venv"}


RE_JS = re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function\*?\s+(\w+)|class\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>)")
EXTENSIONES_MAPA = {".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".htm", ".go", ".rs", ".java", ".kt", ".c", ".h", ".cpp", ".hpp", ".cs", ".rb", ".php", ".swift", ".sh", ".lua", ".dart"}
MAX_ARCHIVOS_MAPA = 2000


def _simbolos_js(texto):
    out = []
    for n, linea in enumerate(texto.splitlines(), 1):
        m = RE_JS.match(linea)
        if m:
            nombre = next(g for g in m.groups() if g)
            tipo = "class" if re.search(r"\bclass\s+\w+", linea) else "function"
            out.append(f"{tipo} {nombre} (línea {n})")
    return out


def _simbolos_generico(texto):
    """Mapa aproximado para otros lenguajes: funciones, clases y tipos por palabras clave comunes."""
    out = []
    patron = re.compile(r"^\s*(?:(?:export|public|private|protected|static|async|pub|final|abstract|inline|override)\s+)*(func|fn|def|function|class|struct|interface|enum|impl|trait|object|module|sub)\s+([A-Za-z_][\w.]*)")
    for n, linea in enumerate(texto.splitlines(), 1):
        m = patron.match(linea)
        if m:
            out.append(f"{m.group(1)} {m.group(2)} (línea {n})")
        if len(out) >= 200:
            break
    return out


def _simbolos_html(texto):
    out = []
    titulo = re.search(r"<title>(.*?)</title>", texto, re.S | re.I)
    if titulo:
        out.append(f"title: {titulo.group(1).strip()[:60]}")
    for mid in re.findall(r'id="([^"]+)"', texto)[:10]:
        out.append(f"id #{mid}")
    return out


def generar_mapa(raiz="."):
    """Mapa del proyecto: Python (clases y funciones con ast), JS/TS (funciones y clases) y HTML (título e ids)."""
    mapa = {}
    contador = 0
    for archivo in sorted(Path(raiz).rglob("*")):
        if not archivo.is_file() or archivo.suffix.lower() not in EXTENSIONES_MAPA:
            continue
        if any(parte in EXCLUIR_DIRS for parte in archivo.parts):
            continue
        contador += 1
        if contador > MAX_ARCHIVOS_MAPA:
            break
        try:
            texto = archivo.read_text(encoding="utf-8", errors="replace")
        except OSError:
            mapa[str(archivo)] = {"error": "no se pudo leer"}
            continue
        ext = archivo.suffix.lower()
        if ext == ".py":
            try:
                import warnings as _w
                _w.filterwarnings("ignore", category=SyntaxWarning)
                arbol = _ast.parse(texto)
            except SyntaxError:
                mapa[str(archivo)] = {"error": "error de sintaxis"}
                continue
            simbolos = []
            for nodo in arbol.body:
                if isinstance(nodo, _ast.ClassDef):
                    simbolos.append(f"class {nodo.name} (línea {nodo.lineno})")
                elif isinstance(nodo, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
                    simbolos.append(f"def {nodo.name} (línea {nodo.lineno})")
        elif ext in (".html", ".htm"):
            simbolos = _simbolos_html(texto)
        elif ext in (".js", ".jsx", ".ts", ".tsx"):
            simbolos = _simbolos_js(texto)
        else:
            simbolos = _simbolos_generico(texto)
        mapa[str(archivo)] = simbolos
    MAPA_ARCHIVO.write_text(json.dumps(mapa, ensure_ascii=False, indent=2), encoding="utf-8")
    return mapa


def regenerar_mapa_si_cambio():
    """Rehace el mapa en cada petición, así siempre refleja los cambios recientes."""
    try:
        generar_mapa(".")
    except OSError:
        pass


def mapa_para_prompt():
    """Versión compacta del mapa para el contexto del modelo (vacía si no existe)."""
    if not MAPA_ARCHIVO.exists():
        return ""
    try:
        mapa = json.loads(MAPA_ARCHIVO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    lineas = []
    for archivo, simbolos in mapa.items():
        if isinstance(simbolos, dict):
            continue
        lineas.append(archivo + ": " + ("; ".join(simbolos) if simbolos else "(sin clases ni funciones)"))
    if not lineas:
        return ""
    return ("\n\nMapa del proyecto (archivos Python y sus clases y funciones; lee un archivo con Read "
            "solo si lo necesitas):\n" + "\n".join(lineas[:200]))


def read_file(path):
    ok, motivo = ruta_permitida(path)
    if not ok:
        return f"BLOQUEADO: {motivo}."
    try:
        texto = Path(path).read_text(encoding="utf-8", errors="replace")
        if len(texto) > MAX_LECTURA:
            return (texto[:MAX_LECTURA]
                    + f"\n\n[... archivo recortado: se muestran {MAX_LECTURA} de {len(texto)} caracteres ...]")
        return texto
    except OSError as e:
        return f"ERROR: {e}"


def write_file(path, content):
    ok, motivo = ruta_permitida(path)
    if not ok:
        return f"BLOQUEADO: {motivo}."
    console.print(Panel(Syntax(content, lenguaje_de(path), theme="monokai", line_numbers=True),
                        title=f"Escribir: {path}", title_align="left", border_style="yellow"))
    if AGRUPADA:
        PENDIENTES.append({"tipo": "write", "path": path, "texto": content})
        return f"PENDIENTE: {path} se guardará al final de la petición, si el usuario confirma."
    if not confirmar(f"¿Guardar {path}?"):
        return "CANCELADO por el usuario."
    try:
        respaldar(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(content, encoding="utf-8")
        return f"OK: {path} guardado." + _verificar_py(path)
    except OSError as e:
        return f"ERROR: {e}"


def edit_file(path, old_string, new_string):
    ok, motivo = ruta_permitida(path)
    if not ok:
        return f"BLOQUEADO: {motivo}."
    try:
        texto = Path(path).read_text(encoding="utf-8")
    except OSError as e:
        return f"ERROR: {e}"
    veces = texto.count(old_string)
    if veces != 1:
        return f"ERROR: el texto aparece {veces} veces (debe aparecer exactamente 1)."
    console.print(Panel(Syntax(f"- {old_string[:300]}\n+ {new_string[:300]}", lenguaje_de(path), theme="monokai"),
                        title=f"Editar: {path}", title_align="left", border_style="yellow"))
    if AGRUPADA:
        PENDIENTES.append({"tipo": "edit", "path": path, "old": old_string, "new": new_string})
        return f"PENDIENTE: cambio en {path} se aplicará al final de la petición, si el usuario confirma."
    if not confirmar(f"¿Aplicar el cambio en {path}?"):
        return "CANCELADO por el usuario."
    respaldar(path)
    Path(path).write_text(texto.replace(old_string, new_string, 1), encoding="utf-8")
    return f"OK: cambio aplicado en {path}." + _verificar_py(path)


INTERACTIVOS = re.compile(r"\s*(python3?|node|bash|sh|zsh|ipython|nano|vim|vi|less|more|top|htop|ssh|mysql)\s*")


def es_interactivo(cmd):
    """Un intérprete o editor sin argumentos se quedaría esperando la terminal: se bloquea."""
    return bool(INTERACTIVOS.fullmatch(cmd))


def _verificar_py(path):
    """Tras escribir un .py, comprueba su sintaxis (avisos incluidos) y lo dice al modelo."""
    if not str(path).endswith(".py"):
        return ""
    r = subprocess.run(["python3", "-W", "error", "-m", "py_compile", str(path)],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode == 0:
        return " Verificación de sintaxis: OK."
    lineas = (r.stderr or "error").strip().splitlines() or ["error"]
    return " Verificación de sintaxis: FALLA. Corrige y vuelve a guardar. " + lineas[-1][:300]


def _ejecutar_seguro(cmd):
    """Ejecuta un comando del usuario; Ctrl+C lo cancela sin cerrar el agente."""
    try:
        return ejecutar_directo(cmd)
    except KeyboardInterrupt:
        return "CANCELADO: comando interrumpido con Ctrl+C."


def run_command(cmd):
    if es_interactivo(cmd):
        return 'BLOQUEADO: comando interactivo. Usa un archivo, por ejemplo: python3 archivo.py'
    motivo = es_prohibido(cmd)
    if motivo:
        return f"BLOQUEADO: {motivo}"
    print(f"\n$ {cmd}")
    if not confirmar("¿Ejecutar este comando?"):
        return "CANCELADO por el usuario."
    try:
        r = subprocess.run(cmd, shell=True, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        salida = (r.stdout + r.stderr).strip() or "(sin salida)"
        return f"{salida[-MAX_SALIDA:]}\n[exit {r.returncode}]"
    except subprocess.TimeoutExpired:
        return "ERROR: el comando tardó demasiado."


def analisis_estatico(raiz="."):
    """Revisa sintaxis de los .py del proyecto antes de las pruebas. Solo informa, no bloquea."""
    problemas = []
    for archivo in sorted(Path(raiz).rglob("*.py")):
        if any(parte in EXCLUIR_DIRS for parte in archivo.parts):
            continue
        try:
            _ast.parse(archivo.read_text(encoding="utf-8", errors="replace"), filename=str(archivo))
        except SyntaxError as e:
            problemas.append(f"{archivo}:{e.lineno}: error de sintaxis: {e.msg}")
    return problemas


TODO_ARCHIVO = Path(".chronocode_todo.json")
SKILLS_DIR = Path.home() / ".chronocode" / "skills"
MAX_SKILL = 6000   # caracteres máximos que se cargan de un skill


def _leer_skill_meta(carpeta):
    """Nombre y descripción de un skill (primeras líneas de SKILL.md)."""
    archivo = carpeta / "SKILL.md"
    try:
        texto = archivo.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return None
    nombre, descripcion = carpeta.name, ""
    for linea in texto.splitlines():
        if linea.lower().startswith("name:"):
            nombre = linea.split(":", 1)[1].strip() or nombre
        elif linea.lower().startswith("description:"):
            descripcion = linea.split(":", 1)[1].strip()
    return {"nombre": nombre, "descripcion": descripcion, "carpeta": carpeta}


def listar_skills():
    if not SKILLS_DIR.is_dir():
        return []
    return [m for m in (_leer_skill_meta(c) for c in sorted(SKILLS_DIR.iterdir()) if c.is_dir()) if m]


def skill_importar(ruta):
    """Importa un .md o .txt de YouSkills como skill del agente. Muestra el contenido y pide confirmación."""
    origen = Path(os.path.expanduser(ruta.strip()))
    if origen.suffix.lower() not in (".md", ".txt") or not origen.is_file():
        return "Indica un archivo .md o .txt que exista. Ejemplo: /skills importar ~/Download/revisar-log.md"
    if origen.stat().st_size > 20000:
        return "El archivo es demasiado grande para ser un skill (máximo 20 KB)."
    texto = origen.read_text(encoding="utf-8", errors="replace")
    lineas = [l for l in texto.splitlines() if l.strip()]
    nombre = origen.stem.strip().lower().replace(" ", "-")
    if lineas and lineas[0].startswith("#"):
        nombre = lineas[0].lstrip("#").strip().lower().replace(" ", "-")
    nombre = re.sub(r"[^a-z0-9-]", "", nombre)[:60]
    if not nombre:
        return "No pude obtener un nombre válido para el skill."
    desc = ""
    for l in lineas[1:4]:
        if not l.startswith("#") and not l.lower().startswith("instrucciones"):
            desc = l.strip()
            break
    print("Se va a importar el skill: " + nombre)
    print("Descripción: " + (desc or "(sin descripción)"))
    print("--- contenido ---")
    print(texto[:1500])
    print("--- fin ---")
    if not confirmar("¿Guardar el skill " + nombre + " en el agente?"):
        return "Cancelado: no se guardó nada."
    carpeta = SKILLS_DIR / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    cabecera = "---\nname: " + nombre + "\ndescription: " + (desc or "Skill importado de YouSkills") + "\n---\n\n"
    (carpeta / "SKILL.md").write_text(cabecera + texto, encoding="utf-8")
    return "Skill importado: " + nombre + ". Úsalo cuando la tarea coincida con su descripción."


def skills_para_prompt():
    """Solo nombres y descripciones: el cuerpo se carga cuando el agente lo pide."""
    skills = listar_skills()
    if not skills:
        return ""
    lineas = [f"- {m['nombre']}: {m['descripcion'] or '(sin descripción)'}" for m in skills]
    return ("\n\nSkills disponibles (instrucciones que puedes cargar con la herramienta Skill "
            "cuando la tarea coincida):\n" + "\n".join(lineas))


def Skill(nombre):
    """Carga el cuerpo de un skill (máximo MAX_SKILL caracteres). Solo texto, nunca ejecuta nada."""
    carpeta = SKILLS_DIR / str(nombre)
    if not carpeta.is_dir() or carpeta.resolve().parent != SKILLS_DIR.resolve():
        return f"ERROR: no existe el skill '{nombre}'."
    try:
        texto = (carpeta / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return f"ERROR: el skill '{nombre}' no tiene SKILL.md."
    return texto[:MAX_SKILL]


def BorrarSkill(nombre):
    """Borra un skill de la carpeta de skills (pide confirmación). No toca nada fuera de ella."""
    import shutil as _sh
    carpeta = SKILLS_DIR / str(nombre)
    if not carpeta.is_dir() or carpeta.resolve().parent != SKILLS_DIR.resolve():
        return f"ERROR: no existe el skill '{nombre}'."
    console.print(Panel(f"Vas a borrar el skill: {nombre}", title="Borrar skill", border_style="red", expand=False))
    if not confirmar(f"¿Borrar el skill {nombre}?"):
        return "CANCELADO por el usuario."
    _sh.rmtree(carpeta)
    return f"OK: skill {nombre} borrado."


def CrearSkill(nombre, descripcion, contenido):
    """Crea un skill nuevo (pide confirmación). Solo texto."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]{1,40}", str(nombre)):
        return "BLOQUEADO: el nombre solo puede tener minúsculas, números y guiones (2 a 41 caracteres)."
    carpeta = SKILLS_DIR / nombre
    texto = f"---\nname: {nombre}\ndescription: {descripcion}\n---\n\n{contenido}\n"
    console.print(Panel(texto[:1500], title=f"Crear skill: {nombre}", border_style="yellow"))
    if not confirmar(f"¿Crear el skill {nombre}?"):
        return "CANCELADO por el usuario."
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "SKILL.md").write_text(texto, encoding="utf-8")
    return f"OK: skill {nombre} creado en {carpeta}."


def TodoWrite(tareas):
    """Guarda y muestra la lista de tareas de la petición (pendiente, en curso o hecha)."""
    if isinstance(tareas, str):
        try:
            tareas = json.loads(tareas)
        except json.JSONDecodeError:
            return "ERROR: la lista de tareas no es JSON válido."
    limpias = []
    for t in tareas or []:
        if isinstance(t, dict):
            texto = str(t.get("texto", "")).strip()
            estado = str(t.get("estado", "pendiente"))
        else:
            texto = str(t).strip()
            estado = "pendiente"
        if texto:
            limpias.append({"texto": texto,
                            "estado": estado if estado in ("pendiente", "en curso", "hecha") else "pendiente"})
    TODO_ARCHIVO.write_text(json.dumps(limpias, ensure_ascii=False, indent=2), encoding="utf-8")
    simbolos = {"hecha": "[x]", "en curso": "[~]", "pendiente": "[ ]"}
    lineas = [f"{simbolos[t['estado']]} {t['texto']}" for t in limpias]
    console.print(Panel("\n".join(lineas) or "(vacía)", title="Lista de tareas", border_style="cyan", expand=False))
    hechas = sum(1 for t in limpias if t["estado"] == "hecha")
    return f"OK: lista actualizada ({hechas}/{len(limpias)} hechas)."


def Instalar(paquete):
    """Instala un paquete con pkg (solo en Termux) y pide confirmación."""
    import shutil as _sh
    if not re.fullmatch(r"[a-z0-9][a-z0-9+.\-]{0,50}", str(paquete)):
        return "BLOQUEADO: nombre de paquete no válido."
    if not (os.environ.get("PREFIX", "").startswith("/data/data/com.termux") and _sh.which("pkg")):
        return "ERROR: Instalar solo funciona en Termux (no encuentro pkg)."
    return run_command(f"pkg install -y {paquete}")


def run_tests():
    """Detecta y ejecuta las pruebas del proyecto."""
    problemas = analisis_estatico(".")
    if problemas:
        console.print(Text(f"Análisis previo: {len(problemas)} error(es) de sintaxis", style="yellow"))
        for linea in problemas[:20]:
            console.print(Text("  " + linea, style="yellow"))
    aviso = ("Análisis previo: " + str(len(problemas)) + " error(es) de sintaxis:\n"
             + "\n".join(problemas[:20]) + "\n\n") if problemas else ""
    if Path("package.json").is_file() and '"test"' in Path("package.json").read_text(encoding="utf-8"):
        return aviso + run_command("npm test")
    if any(Path(".").glob("test_*.py")) or Path("tests").is_dir():
        return aviso + run_command("python3 -m pytest -q || python3 -m unittest discover -q")
    return aviso + "No encontré pruebas (package.json con 'test', test_*.py o carpeta tests/)."


MAX_RESULTADOS = 200


def Glob(pattern, root="."):
    """Busca archivos que coincidan con un patrón (por ejemplo **/*.py)."""
    rutas = sorted(_glob.glob(os.path.join(root, pattern), recursive=True))
    rutas = [r for r in rutas if ruta_permitida(r)[0]]
    if not rutas:
        return "Sin coincidencias."
    extra = "" if len(rutas) <= MAX_RESULTADOS else f"\n[... {len(rutas) - MAX_RESULTADOS} más ...]"
    return "\n".join(rutas[:MAX_RESULTADOS]) + extra


def Grep(pattern, path="."):
    """Busca un texto (expresión regular) dentro de los archivos de una carpeta."""
    try:
        regex = re.compile(pattern)
    except re.error as e:
        return f"ERROR: expresión regular inválida: {e}"
    base = Path(path).expanduser()
    if not base.exists():
        return f"ERROR: no existe {path}"
    archivos = [base] if base.is_file() else base.rglob("*")
    encontrados = []
    for archivo in archivos:
        if not archivo.is_file() or not ruta_permitida(str(archivo))[0]:
            continue
        if any(parte in {".git", "node_modules", "__pycache__", ".chronocode_backups"} for parte in archivo.parts):
            continue
        try:
            if archivo.stat().st_size > 1_000_000:
                continue
            for n, linea in enumerate(archivo.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if regex.search(linea):
                    encontrados.append(f"{archivo}:{n}: {linea.strip()[:200]}")
                    if len(encontrados) >= MAX_RESULTADOS:
                        return "\n".join(encontrados) + "\n[... resultados truncados ...]"
        except OSError:
            continue
    return "\n".join(encontrados) or "Sin coincidencias."


def ejecutar_directo(cmd):
    """Comando escrito por el usuario con !: sin modelo y sin pedir confirmación, pero con denylist."""
    if es_interactivo(cmd):
        return 'BLOQUEADO: comando interactivo. Usa un archivo, por ejemplo: python3 archivo.py'
    motivo = es_prohibido(cmd)
    if motivo:
        return f"BLOQUEADO: {motivo}"
    try:
        r = subprocess.run(cmd, shell=True, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=120, cwd=os.getcwd())
    except subprocess.TimeoutExpired:
        return "ERROR: el comando tardó demasiado."
    except OSError as e:
        return f"ERROR al ejecutar: {e}"
    salida = (r.stdout + r.stderr).strip() or "(sin salida)"
    return salida[-MAX_SALIDA:]


def Delete(path):
    """Borra un archivo o una carpeta legal dentro de la carpeta de trabajo. Siempre pide confirmación."""
    p = Path(path).expanduser()
    ok, motivo = ruta_permitida(str(p))
    if not ok:
        return f"BLOQUEADO: {motivo}."
    resuelto = p.resolve()
    if resuelto in (Path.cwd().resolve(), Path.home().resolve()):
        return "BLOQUEADO: no se puede borrar la carpeta de trabajo ni tu carpeta personal."
    if not p.exists():
        return f"ERROR: no existe {path}."
    if p.is_dir():
        total = sum(1 for x in p.rglob("*") if x.is_file())
        detalle = f"carpeta con {total} archivo(s)"
    else:
        detalle = "archivo"
    console.print(Panel(f"Vas a borrar: {path} ({detalle})", title="Borrar", border_style="red", expand=False))
    if not confirmar(f"¿Borrar {path} definitivamente?"):
        return "CANCELADO por el usuario."
    try:
        if p.is_file():
            respaldar(path)   # permite /rewind para archivos
            p.unlink()
        else:
            shutil.rmtree(p)
    except OSError as e:
        return f"ERROR al borrar: {e}"
    return f"OK: {path} borrado."


HERRAMIENTAS = {
    "Read": read_file, "Write": write_file, "Edit": edit_file,
    "Bash": run_command, "run_tests": run_tests,
    "Glob": Glob, "Grep": Grep, "Delete": Delete,
}


def _esquema(nombre, descripcion, props=None, requeridos=None):
    return {"type": "function", "function": {
        "name": nombre, "description": descripcion,
        "parameters": {"type": "object", "properties": props or {}, "required": requeridos or []}}}


ESQUEMAS = [
    _esquema("Read", "Lee un archivo completo. Úsala cuando el usuario pida revisar o mostrar un archivo.",
             {"path": {"type": "string"}}, ["path"]),
    _esquema("Write", "Crea un archivo nuevo desde cero. No la uses para cambiar partes de un archivo existente.",
             {"path": {"type": "string"}, "content": {"type": "string"}}, ["path", "content"]),
    _esquema("Edit", "Cambia solo una parte de un archivo existente (por ejemplo un color o una línea con error). No borra lo demás.",
             {"path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}},
             ["path", "old_string", "new_string"]),
    _esquema("Delete", "Borra un archivo o una carpeta del proyecto. Úsala solo si el usuario lo pide claramente. Siempre pide confirmación.",
             {"path": {"type": "string"}}, ["path"]),
    _esquema("Glob", "Busca archivos por nombre o patrón, por ejemplo **/*.py. Úsala para encontrar archivos.",
             {"pattern": {"type": "string"}, "root": {"type": "string"}}, ["pattern"]),
    _esquema("Grep", "Busca un texto o expresión regular dentro de los archivos. Úsala para encontrar dónde aparece algo.",
             {"pattern": {"type": "string"}, "path": {"type": "string"}}, ["pattern"]),
    _esquema("Bash", "Ejecuta un comando de Termux como si fuera el usuario: instalar, correr un servidor, listar archivos o ver errores.",
             {"cmd": {"type": "string"}}, ["cmd"]),
    _esquema("run_tests", "Ejecuta las pruebas del proyecto. Úsala después de cambiar código."),
]


HERRAMIENTAS["TodoWrite"] = TodoWrite
HERRAMIENTAS["Skill"] = Skill
HERRAMIENTAS["BorrarSkill"] = BorrarSkill
HERRAMIENTAS["CrearSkill"] = CrearSkill
HERRAMIENTAS["Instalar"] = Instalar
ESQUEMAS.append(_esquema("TodoWrite",
    "Lista de tareas de una petición grande. Úsala para planear pasos y marcarlos al avanzar (estado: pendiente, en curso o hecha).",
    {"tareas": {"type": "array", "items": {"type": "object", "properties": {
        "texto": {"type": "string"},
        "estado": {"type": "string", "enum": ["pendiente", "en curso", "hecha"]}}}}},
    ["tareas"]))
ESQUEMAS.append(_esquema("Skill",
    "Carga las instrucciones completas de un skill de la lista de skills cuando la tarea coincida.",
    {"nombre": {"type": "string"}}, ["nombre"]))
ESQUEMAS.append(_esquema("BorrarSkill",
    "Borra un skill de la lista (pide confirmación). Úsala solo si el usuario lo pide.",
    {"nombre": {"type": "string"}}, ["nombre"]))
ESQUEMAS.append(_esquema("CrearSkill",
    "Crea un skill nuevo con instrucciones en texto (pide confirmación). Nunca incluyas código para ejecutar.",
    {"nombre": {"type": "string"}, "descripcion": {"type": "string"}, "contenido": {"type": "string"}},
    ["nombre", "descripcion", "contenido"]))
ESQUEMAS.append(_esquema("Instalar",
    "Instala un paquete en Termux con pkg (pide confirmación). Úsala cuando falte una herramienta.",
    {"paquete": {"type": "string"}}, ["paquete"]))


def ejecutar(nombre, args):
    if nombre.startswith('mcp__'):
        return mcp_leer_tool(nombre, args)
    if nombre not in HERRAMIENTAS:
        return f"ERROR: herramienta desconocida '{nombre}'."
    try:
        return str(HERRAMIENTAS[nombre](**args))
    except TypeError as e:
        return f"ERROR en argumentos: {e}"


# ---------------- Bucle agéntico ----------------
def proveedores_activos():
    return [p for p in PROVEEDORES if os.getenv(p["env"], "").strip()]


ESPERA_MAX_LIMITE = 60  # segundos máximos que se espera ante un 429 antes de pasar al siguiente proveedor


def _segundos_de_espera(r):
    """Lee cuánto pide esperar el proveedor tras un 429. Devuelve None si no lo dice o no se entiende.

    Acepta 'retry-after' en segundos y el formato de Groq/OpenAI en 'x-ratelimit-reset-*'
    (por ejemplo '59.07s', '1m2s', '450ms', '8h23m59.9s')."""
    cabeceras = getattr(r, "headers", None) or {}
    # Si se acabaron las peticiones (p. ej. el cupo diario), manda 'reset-requests'; si no, 'reset-tokens'.
    if str(cabeceras.get("x-ratelimit-remaining-requests", "")).strip() == "0":
        orden = ("retry-after", "x-ratelimit-reset-requests")
    else:
        orden = ("retry-after", "x-ratelimit-reset-tokens")
    for nombre in orden:
        valor = cabeceras.get(nombre)
        if not valor:
            continue
        valor = str(valor).strip()
        try:
            return float(valor)
        except ValueError:
            pass
        partes = re.findall(r"(\d+(?:\.\d+)?)(ms|h|m|s)", valor)
        if partes and "".join(n + u for n, u in partes) == valor:
            factor = {"h": 3600, "m": 60, "s": 1, "ms": 0.001}
            return sum(float(n) * factor[u] for n, u in partes)
    return None


def _es_fallo_de_herramienta(r):
    """True si el proveedor rechazó la llamada a una herramienta que generó el modelo (Groq: tool_use_failed).

    Es un fallo aleatorio del modelo: repetir la misma petición suele funcionar."""
    if r.status_code != 400:
        return False
    try:
        return "tool_use_failed" in r.text
    except (AttributeError, TypeError):
        return False


def _post_con_reintentos(url, **kwargs):
    """POST con hasta 3 intentos.

    Reintenta en fallos de red, 5xx, 400 'tool_use_failed' (el modelo generó mal una herramienta)
    y 429 cuando el proveedor pide esperar como mucho ESPERA_MAX_LIMITE segundos."""
    import time as _t
    ultimo = None
    for intento in range(3):
        try:
            r = requests.post(url, **kwargs)
            if r.status_code >= 500 and intento < 2:
                ultimo = r
                _t.sleep(2 * (intento + 1))
                continue
            if _es_fallo_de_herramienta(r) and intento < 2:
                print("  El modelo generó mal una herramienta. Repito la petición...")
                ultimo = r
                continue
            if r.status_code == 429 and intento < 2:
                espera = _segundos_de_espera(r)
                if espera is not None and espera <= ESPERA_MAX_LIMITE:
                    espera = max(1.0, espera + 1)
                    print(f"  El proveedor pide esperar {espera:.0f} s por el límite de uso. Espero y reintento...")
                    ultimo = r
                    _t.sleep(espera)
                    continue
            return r
        except requests.ConnectionError as e:
            ultimo = e
            if intento < 2:
                _t.sleep(2 * (intento + 1))
    if isinstance(ultimo, Exception):
        raise ultimo
    return ultimo


USO_FILE = Path.home() / ".chronocode" / "uso.jsonl"
TOKENS_SESION = {"entrada": 0, "salida": 0}


CONFIG_FILE = Path.home() / ".chronocode" / "config.json"


def leer_limite():
    try:
        return int(json.loads(CONFIG_FILE.read_text(encoding="utf-8")).get("limite_tokens_sesion", 0))
    except (OSError, ValueError, json.JSONDecodeError):
        return 0


def guardar_limite(n):
    datos = {}
    try:
        datos = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    datos["limite_tokens_sesion"] = int(n)
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


MODELOS_PREDETERMINADOS = {p["nombre"]: p["modelo"] for p in PROVEEDORES}


def _leer_config():
    try:
        datos = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return datos if isinstance(datos, dict) else {}
    except (OSError, ValueError, json.JSONDecodeError):
        return {}


def aplicar_modelos_guardados():
    """Aplica los modelos elegidos con /modelo usar (guardados en config.json) sobre los predeterminados."""
    elegidos = _leer_config().get("modelos") or {}
    if not isinstance(elegidos, dict):
        return
    for prov in PROVEEDORES:
        valor = elegidos.get(prov["nombre"])
        if isinstance(valor, str) and valor.strip():
            prov["modelo"] = valor.strip()


def modelo_usar(nombre, modelo):
    """Elige el modelo de un proveedor y lo guarda en config.json. Con 'predeterminado' vuelve al de fábrica."""
    prov = _proveedor_por_nombre(nombre)
    if prov is None:
        return "Proveedor no válido. Usa /proveedores para ver los nombres."
    modelo = (modelo or "").strip()
    if not modelo or any(c.isspace() for c in modelo):
        return "Escribe un solo nombre de modelo. Ejemplo: /modelo usar groq openai/gpt-oss-20b"
    datos = _leer_config()
    elegidos = datos.get("modelos") if isinstance(datos.get("modelos"), dict) else {}
    if modelo.lower() in ("predeterminado", "default"):
        elegidos.pop(prov["nombre"], None)
        prov["modelo"] = MODELOS_PREDETERMINADOS[prov["nombre"]]
        mensaje = prov["nombre"] + " vuelve a su modelo predeterminado: " + prov["modelo"] + "."
    else:
        elegidos[prov["nombre"]] = modelo
        prov["modelo"] = modelo
        mensaje = ("Modelo de " + prov["nombre"] + ": " + modelo + ". Si no existe para tu clave, verás un error 404; "
                   "revisa los disponibles con /modelo lista " + prov["nombre"].lower() + ".")
    datos["modelos"] = elegidos
    try:
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as e:
        return "No pude guardar la configuración: " + str(e)
    return mensaje


def limite_superado():
    lim = leer_limite()
    return lim > 0 and (TOKENS_SESION["entrada"] + TOKENS_SESION["salida"]) >= lim


def registrar_uso(prov, entrada, salida):
    """Guarda el consumo de una petición en un registro local. No se muestra en pantalla."""
    try:
        entrada = int(entrada or 0)
        salida = int(salida or 0)
    except (TypeError, ValueError):
        return
    TOKENS_SESION["entrada"] += entrada
    TOKENS_SESION["salida"] += salida
    try:
        USO_FILE.parent.mkdir(parents=True, exist_ok=True)
        linea = {"fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
                 "proveedor": prov.get("nombre", prov.get("tipo", "?")),
                 "modelo": prov.get("modelo"), "entrada": entrada, "salida": salida}
        with open(USO_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(linea, ensure_ascii=False) + "\n")
    except OSError:
        pass


def explicar_error_proveedor(prov, r):
    """Convierte un código HTTP en una frase con el paso siguiente. Mantiene el detalle técnico al final."""
    nombre = prov.get("nombre", prov.get("tipo", "el proveedor"))
    detalle = r.text[:150].replace("\n", " ")
    if r.status_code in (401, 403):
        consejo = ("la clave de " + nombre + " no es válida o no tiene permiso. Revísala con /key o "
                   "genera una nueva en el panel de " + nombre + ".")
    elif r.status_code == 404:
        consejo = ("el modelo " + str(prov.get("modelo")) + " no existe para tu cuenta. "
                   "Lista los disponibles con /modelo lista y cámbialo con /modelo usar.")
    elif r.status_code == 429:
        consejo = ("llegaste al límite de peticiones de " + nombre + ". Espera un minuto o revisa tu cuota.")
    elif r.status_code >= 500:
        consejo = nombre + " tiene problemas en este momento. Inténtalo de nuevo en unos minutos."
    else:
        consejo = "el proveedor respondió con un error. Inténtalo de nuevo o cambia de modelo."
    return "No se pudo completar la petición: " + consejo + " (HTTP " + str(r.status_code) + ": " + detalle + ")"


def llamar_modelo(prov, mensajes):
    """Devuelve el mensaje del asistente con el mismo formato para todos los proveedores."""
    if prov.get("tipo") == "anthropic":
        return _llamar_anthropic(prov, mensajes)
    return llamar_modelo_openai(prov, mensajes)


def _a_formato_anthropic(mensajes):
    """Convierte el historial (formato OpenAI) al formato de mensajes de Anthropic."""
    system = "\n\n".join(m["content"] for m in mensajes if m["role"] == "system")
    salida = []
    for m in mensajes:
        if m["role"] == "system":
            continue
        if m["role"] == "assistant":
            bloques = []
            if m.get("content"):
                bloques.append({"type": "text", "text": m["content"]})
            for llamada in m.get("tool_calls") or []:
                try:
                    entrada = json.loads(llamada["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    entrada = {}
                bloques.append({"type": "tool_use", "id": llamada["id"],
                                "name": llamada["function"]["name"], "input": entrada})
            salida.append({"role": "assistant", "content": bloques or [{"type": "text", "text": "..."}]})
        elif m["role"] == "tool":
            bloque = {"type": "tool_result", "tool_use_id": m["tool_call_id"],
                      "content": m.get("content") or ""}
            ultimo = salida[-1] if salida else None
            if (ultimo and ultimo["role"] == "user" and isinstance(ultimo["content"], list)
                    and ultimo["content"] and ultimo["content"][0].get("type") == "tool_result"):
                ultimo["content"].append(bloque)
            else:
                salida.append({"role": "user", "content": [bloque]})
        else:
            salida.append({"role": "user", "content": m["content"]})
    return system, salida


def _llamar_anthropic(prov, mensajes):
    system, msgs = _a_formato_anthropic(mensajes)
    headers = {"x-api-key": os.getenv(prov["env"]).strip(),
               "anthropic-version": "2023-06-01",
               "Content-Type": "application/json"}
    herramientas = [{"name": e["function"]["name"], "description": e["function"]["description"],
                     "input_schema": e["function"]["parameters"]} for e in _todos_esquemas()]
    payload = {"model": prov["modelo"], "max_tokens": 4096, "system": system,
               "messages": msgs, **({} if ESTADO_PLAN["sin_herramientas"] else {"tools": herramientas})}
    r = _post_con_reintentos(prov["url"], headers=headers, json=payload, timeout=TIMEOUT)
    if r.status_code != 200:
        raise RuntimeError(explicar_error_proveedor(prov, r))
    datos = r.json()
    uso = datos.get("usage") or {}
    registrar_uso(prov, uso.get("input_tokens"), uso.get("output_tokens"))
    bloques = datos.get("content", [])
    texto = "".join(b.get("text", "") for b in bloques if b.get("type") == "text")
    llamadas = [{"id": b["id"], "type": "function",
                 "function": {"name": b["name"], "arguments": json.dumps(b.get("input") or {})}}
                for b in bloques if b.get("type") == "tool_use"]
    return {"content": texto, "tool_calls": llamadas}


def llamar_modelo_openai(prov, mensajes):
    headers = {"Authorization": f"Bearer {os.getenv(prov['env']).strip()}",
               "Content-Type": "application/json"}
    payload = {"model": prov["modelo"], "messages": mensajes}
    if not ESTADO_PLAN["sin_herramientas"]:
        payload["tools"] = _todos_esquemas()
        payload["tool_choice"] = "auto"
    r = _post_con_reintentos(prov["url"], headers=headers, json=payload, timeout=TIMEOUT)
    if r.status_code != 200:
        raise RuntimeError(explicar_error_proveedor(prov, r))
    datos = r.json()
    uso = datos.get("usage") or {}
    registrar_uso(prov, uso.get("prompt_tokens"), uso.get("completion_tokens"))
    return datos["choices"][0]["message"]


PATRONES_SECRETOS = [
    (r"AIza[0-9A-Za-z_\-]{35}", "clave de Google/Gemini"),
    (r"gsk_[0-9A-Za-z]{20,}", "clave de Groq"),
    (r"sk-[0-9A-Za-z_\-]{20,}", "clave de OpenAI o compatible"),
    (r"ghp_[0-9A-Za-z]{30,}|github_pat_[0-9A-Za-z_]{20,}", "token de GitHub"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "clave privada"),
]


def secretos_en(texto):
    """Devuelve el tipo de secreto encontrado en el texto, o None."""
    for patron, nombre in PATRONES_SECRETOS:
        if re.search(patron, texto or ""):
            return nombre
    return None


AGRUPADA = os.getenv("CHRONO_CONFIRMAR_AGRUPADA") == "1"
PENDIENTES = []


def aplicar_pendientes():
    """Muestra todas las operaciones de la petición y pide una sola confirmación para aplicarlas."""
    if not PENDIENTES:
        return ""
    lineas = []
    for op in PENDIENTES:
        if op["tipo"] == "write":
            lineas.append("Crear o reemplazar " + op["path"] + " (" + str(len(op["texto"])) + " caracteres)")
        else:
            lineas.append("Cambiar en " + op["path"] + ": '" + op["old"][:60] + "' por '" + op["new"][:60] + "'")
    console.print(Panel("\n".join(lineas), title="Cambios de esta petición (" + str(len(PENDIENTES)) + ")",
                        border_style="yellow", expand=False))
    if not confirmar("¿Aplicar todos estos cambios?"):
        PENDIENTES.clear()
        return "Ningún cambio aplicado: cancelado por el usuario."
    aplicados = []
    for op in list(PENDIENTES):
        try:
            if op["tipo"] == "write":
                respaldar(op["path"])
                Path(op["path"]).parent.mkdir(parents=True, exist_ok=True)
                Path(op["path"]).write_text(op["texto"], encoding="utf-8")
                aplicados.append("OK: " + op["path"] + " guardado.")
            else:
                texto = Path(op["path"]).read_text(encoding="utf-8")
                if texto.count(op["old"]) != 1:
                    aplicados.append("ERROR en " + op["path"] + ": el texto ya no aparece una sola vez.")
                    continue
                respaldar(op["path"])
                Path(op["path"]).write_text(texto.replace(op["old"], op["new"], 1), encoding="utf-8")
                aplicados.append("OK: cambio aplicado en " + op["path"] + ".")
        except OSError as e:
            aplicados.append("ERROR en " + op["path"] + ": " + str(e))
    PENDIENTES.clear()
    return "\n".join(aplicados)


PALABRAS_AFIRMACION = re.compile(
    r"\b(he (creado|guardado|renombrado|corregido|editado|aplicado|borrado|eliminado|ejecutado|instalado|cambiado)"
    r"|se (ha|han) (creado|guardado|renombrado|corregido|aplicado|eliminado|borrado|cambiado))\b", re.IGNORECASE)


NEGACION_ARCHIVO = re.compile(r"\b(no existe|no se encontr[oó]|no encontr[eé]|no hay ning[uú]n archivo)\b", re.IGNORECASE)


def revisar_afirmaciones(texto, resultados):
    """Compara lo que dice el modelo con lo que devolvieron las herramientas en esta petición."""
    if NEGACION_ARCHIVO.search(texto or "") and any(
            n == "Read" and r.strip() and not r.startswith("ERROR") for n, r in resultados):
        texto = texto + "\n\n⚠️ Aviso: el texto dice que algo no existe, pero la herramienta sí lo leyó. Revisa la ruta."
    if not PALABRAS_AFIRMACION.search(texto or ""):
        return texto
    exito = any(r.startswith("OK") for _, r in resultados)
    no_hechas = [n + ": " + r.splitlines()[0][:120] for n, r in resultados
                 if r.startswith(("ERROR", "BLOQUEADO", "CANCELADO")) or "Ningún cambio aplicado" in r]
    if not exito:
        return (texto + "\n\n⚠️ Aviso: el texto dice que hice un cambio, pero ninguna herramienta "
                "lo confirmó en esta petición. Revisa tus archivos.")
    if no_hechas:
        return texto + "\n\n⚠️ Aviso: algunas acciones no se completaron:\n" + "\n".join(no_hechas)
    return texto


PIDE_RENOMBRAR = re.compile(r"\brenombr|\brename|\bcambi\w*\s+(?:el\s+)?nombre", re.IGNORECASE)
_IDENTIFICADOR = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _nombres_quitados(viejo, nuevo):
    """Identificadores que estaban en el texto viejo de un Edit y ya no están en el nuevo (p. ej. 'precio' -> 'total')."""
    import keyword
    antes = set(_IDENTIFICADOR.findall(viejo or ""))
    despues = set(_IDENTIFICADOR.findall(nuevo or ""))
    return {n for n in antes - despues if len(n) >= 3 and not keyword.iskeyword(n)}


def restos_de_renombrado(quitados_por_archivo):
    """Busca, en los archivos editados, los nombres que el renombrado debía eliminar.

    Recibe {ruta: {nombres}} y devuelve líneas 'ruta:N: texto' donde el nombre sigue apareciendo
    como palabra completa. Solo lee; no cambia nada."""
    todos = set().union(*quitados_por_archivo.values()) if quitados_por_archivo else set()
    if not todos:
        return []
    patron = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(n) for n in sorted(todos)) + r")(?![A-Za-z0-9_])")
    restos = []
    for ruta in quitados_por_archivo:
        try:
            lineas = Path(ruta).read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for i, linea in enumerate(lineas, 1):
            if patron.search(linea):
                restos.append(f"{ruta}:{i}: {linea.strip()[:120]}")
    return restos


def redactar_secretos(texto):
    """Sustituye claves con formato conocido por [oculto] antes de enviar un resultado al modelo."""
    for patron, _ in PATRONES_SECRETOS:
        texto = re.sub(patron, "[oculto]", texto or "")
    return texto


def _ocultar_bloques_largos(texto, escritos):
    """Si el turno creó o editó archivos, el resumen no repite su código: los bloques largos se sustituyen por una línea."""
    nombres = ", ".join(sorted({Path(str(r)).name for r in escritos})) or "el archivo"

    def sustituir(m):
        bloque = m.group(0)
        if bloque.count("\n") < 6:
            return bloque
        return "(código omitido en el resumen; está guardado en " + nombres + ")"

    return re.sub(r"```.*?```", sustituir, texto, flags=re.S)


def responder(historial):
    """Repite: pide al modelo, ejecuta herramientas, devuelve resultados, hasta texto final."""
    provs = proveedores_activos()
    if not provs:
        return "No hay ninguna API Key en .env (por ejemplo GROQ_API_KEY=...)."
    if limite_superado():
        return ("Límite de tokens de la sesión alcanzado. Sube el límite con /tokens limite N "
                "o quítalo con /tokens limite 0.")
    recientes = historial[-MAX_MENSAJES_ENVIO:]
    while recientes and recientes[0]["role"] != "user":
        recientes = recientes[1:]
    ultimo_usuario = next((m.get("content", "") for m in reversed(recientes) if m.get("role") == "user"), "")
    tipo = secretos_en(ultimo_usuario)
    if tipo and not confirmar("Tu mensaje parece contener una " + tipo + ". ¿Enviarlo al modelo de todos modos?"):
        console.print(Text("Mensaje no enviado. Quita la clave y vuelve a intentarlo.", style="yellow"))
        return
    mensajes = [{"role": "system", "content": REGLAS + memoria_para_prompt() + mapa_para_prompt() + skills_para_prompt()}] + recientes
    hechos = []
    turno_resultados = []
    vistos = set()
    correcciones = 0
    cambios_antes = len(_leer_indice())
    pide_renombrar = bool(PIDE_RENOMBRAR.search(ultimo_usuario or ""))
    quitados = {}            # {ruta: {nombres}} que los Edit de esta petición quitaron
    renombrado_revisado = False
    for _ in range(MAX_PASOS):
        msg = None
        for prov in provs:
            try:
                msg = llamar_modelo(prov, mensajes)
                break
            except (requests.RequestException, RuntimeError, KeyError) as e:
                print(f"[{prov['nombre']}] {explicar_error(e)} Pruebo el siguiente.")
        if msg is None:
            if hechos:
                resumen = "Acciones completadas antes del fallo:\n" + "\n".join(hechos)
                historial.append({"role": "assistant", "content": resumen})
                return resumen + "\n\nNingún proveedor respondió para terminar. Revisa tu conexión o tus claves."
            return "Ningún proveedor respondió. Revisa tus claves o inténtalo más tarde."
        llamadas = msg.get("tool_calls") or []
        if not llamadas and pide_renombrar and quitados and not renombrado_revisado:
            renombrado_revisado = True
            restos = restos_de_renombrado(quitados)
            if restos:
                console.print(Text("Verificación del renombrado: el nombre viejo sigue apareciendo. Pido terminarlo.",
                                   style="yellow"))
                mensajes.append({"role": "assistant", "content": msg.get("content") or ""})
                mensajes.append({"role": "user", "content":
                                 "[Verificación automática de ChronoCode] El renombrado no está completo. "
                                 "El nombre viejo sigue apareciendo en:\n" + redactar_secretos("\n".join(restos[:20])) +
                                 "\nTermina el cambio con Edit en cada una de esas líneas y luego responde."})
                continue
        if not llamadas:
            resultado_pendiente = aplicar_pendientes()
            turno_resultados.append(("Aplicar", resultado_pendiente or ""))
            if resultado_pendiente:
                console.print(Text(resultado_pendiente, style="cyan"))
            texto = (msg.get("content") or "").strip()
            tocados = [e["path"] for e in _leer_indice()[cambios_antes:] if str(e.get("path", "")).endswith(".py")]
            if tocados:
                console.print(Text("Verificación final de archivos Python tocados:", style="cyan"))
                for ruta in dict.fromkeys(tocados):
                    v = _verificar_py(ruta)
                    ok = "OK" in v
                    console.print(Text(("  ✓ " if ok else "  ✗ ") + Path(ruta).name + (": OK" if ok else ": " + v.strip()),
                                       style=("green" if ok else "red")))
            texto = revisar_afirmaciones(texto, turno_resultados)
            if pide_renombrar and quitados:
                restos = restos_de_renombrado(quitados)
                if restos:
                    texto += ("\n\n⚠️ Aviso: el renombrado no está completo. El nombre viejo sigue en:\n"
                              + "\n".join(restos[:20]))
            escritos = [e["path"] for e in _leer_indice()[cambios_antes:]]
            if escritos:
                texto = _ocultar_bloques_largos(texto, escritos)
            historial.append({"role": "assistant", "content": texto})
            return texto
        mensajes.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": llamadas})
        for llamada in llamadas:
            try:
                args = json.loads(llamada["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args = None
            nombre = llamada["function"]["name"]
            print(f"  → {nombre}")
            firma = nombre + json.dumps(args, sort_keys=True, ensure_ascii=False) if args is not None else nombre
            if firma in vistos:
                resultado = "Ya hiciste esta misma acción en esta petición. No la repitas: responde con lo que ya obtuviste."
            elif args is None:
                resultado = "ERROR: argumentos inválidos."
            else:
                vistos.add(firma)
                resultado = ejecutar(nombre, args)
                if nombre in ('Write', 'Edit', 'Delete') and str(resultado).startswith('OK'):
                    regenerar_mapa_si_cambio()
                if nombre == "Edit" and str(resultado).startswith("OK") and isinstance(args, dict):
                    nombres = _nombres_quitados(args.get("old_string"), args.get("new_string"))
                    if nombres and args.get("path"):
                        quitados.setdefault(str(args["path"]), set()).update(nombres)
            if resultado.startswith(("BLOQUEADO", "CANCELADO")):
                console.print(Text(f"⛔ {nombre}: {resultado}", style="yellow"))
            if nombre in ("Write", "Edit") and "Verificación de sintaxis:" in resultado:
                ok = "Verificación de sintaxis: OK" in resultado
                console.print(Text(("  ✓ " if ok else "  ✗ ") + "Verificación de sintaxis: " + ("OK" if ok else "FALLA"),
                                   style=("green" if ok else "red")))
                if not ok:
                    correcciones += 1
                    if correcciones > MAX_CORRECCIONES:
                        resultado += "\n[Límite de correcciones alcanzado: el archivo sigue con errores.]"
                    else:
                        resultado += "\n[Hay un error de sintaxis. Corrígelo con Edit y verifica otra vez.]"
            turno_resultados.append((nombre, resultado or ""))
            hechos.append(f"- {nombre}: {resultado.splitlines()[0][:150] if resultado else ''}")
            if nombre in ("run_tests", "Bash") and (resultado.startswith("ERROR") or "[exit " in resultado and "[exit 0]" not in resultado):
                correcciones += 1
                if correcciones > MAX_CORRECCIONES:
                    resultado += "\n[Límite de correcciones alcanzado: no sigo intentando.]"
                else:
                    resultado += "\n[Falló. Lee el error, corrige el código y vuelve a ejecutar. Intento " + str(correcciones) + " de " + str(MAX_CORRECCIONES) + ".]"
            resultado = redactar_secretos(resultado)
            mensajes.append({"role": "tool", "tool_call_id": llamada["id"], "content": resultado})
    return "Se alcanzó el límite de pasos para esta petición."


COMANDOS = [
    ("/help", "Muestra los comandos"),
    ("/clear", "Borra el chat"),
    ("/exit", "Sale del agente"),
    ("/key", "Añade o borra la clave de un proveedor"),
    ("/proveedores", "Muestra los proveedores de IA soportados y si tienen clave"),
    ("/modelo", "Lista o elige modelos: /modelo lista PROVEEDOR · /modelo usar PROVEEDOR MODELO"),
    ("/rewind", "Deshace el último cambio (o los últimos N)"),
    ("/tokens", "Consumo de tokens. Con «limite N» fija un tope por sesión"),
    ("/mcp", "Usa el servicio MCP soportado (GitHub)"),
    ("/memory", "Muestra tu memoria"),
    ("/remember", "Guarda algo en tu memoria"),
    ("/plan", "Propone un plan sin ejecutarlo hasta que lo apruebes"),
    ("/mapa", "Mapa de clases y funciones del proyecto"),
    ("/comando", "Crea y usa tus comandos personalizados: /comando nuevo NOMBRE"),
    ("/products", "Abre la tienda de stickers de ChronoCode"),
    ("/skills importar", "Importa un skill .md o .txt desde tu carpeta de descargas"),
    ("/skills borrar", "Borra un skill por su nombre (pide confirmación)"),
    ("/skills", "Lista tus skills (o /skills nuevo NOMBRE)"),
    ("/diff", "Muestra los cambios de git"),
    ("/file", "Carga un archivo en la conversación"),
]
ULTIMA = {"texto": ""}
ESTADO_PLAN = {"sin_herramientas": False}
CON_ARGUMENTO = {"/file", "/run", "/plan", "/remember"}


def _guardar_env(variable, valor):
    env = Path(__file__).resolve().parent / ".env"
    lineas = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
    lineas = [l for l in lineas if not l.startswith(variable + "=")]
    lineas.append(f'{variable}="{valor}"')
    env.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    try:
        os.chmod(env, 0o600)
    except OSError:
        pass
    os.environ[variable] = valor


def _env_path():
    return Path(__file__).resolve().parent / ".env"


def _leer_env():
    env = _env_path()
    return env.read_text(encoding="utf-8").splitlines() if env.exists() else []


def _escribir_env(lineas):
    env = _env_path()
    env.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    try:
        os.chmod(env, 0o600)
    except OSError:
        pass


def _proveedor_por_nombre(nombre):
    return next((pr for pr in PROVEEDORES if pr["nombre"].lower() == nombre.strip().lower()
                 or pr["env"].lower() == nombre.strip().lower()), None)


def key_agregar(nombre, clave):
    prov = _proveedor_por_nombre(nombre)
    if prov is None:
        return "Proveedor no válido. Usa /proveedores para ver los nombres."
    clave = clave.strip()
    if len(clave) < 8:
        return "La clave parece demasiado corta."
    lineas = [l for l in _leer_env() if not l.startswith(prov["env"] + "=")]
    lineas.append(f'{prov["env"]}="{clave}"')
    _escribir_env(lineas)
    os.environ[prov["env"]] = clave
    return f"Clave de {prov['nombre']} guardada en .env (****{clave[-4:]})."


def key_borrar(nombre):
    prov = _proveedor_por_nombre(nombre)
    if prov is None:
        return "Proveedor no válido."
    lineas = _leer_env()
    nuevas = [l for l in lineas if not l.startswith(prov["env"] + "=")]
    if len(nuevas) == len(lineas):
        return f"No tenías clave guardada para {prov['nombre']}."
    _escribir_env(nuevas)
    os.environ.pop(prov["env"], None)
    return f"Clave de {prov['nombre']} borrada."


def key_listar():
    lineas = []
    for pr in PROVEEDORES:
        valor = os.getenv(pr["env"], "").strip()
        estado = f"****{valor[-4:]}" if valor else "sin clave"
        lineas.append(f"  {pr['nombre']:<14} {estado}")
    return "Claves guardadas:\n" + "\n".join(lineas)


def cambiar_carpeta(destino):
    """Cambia la carpeta de trabajo del agente (lo usa !cd)."""
    destino = destino.strip().strip('"').strip("'") or str(Path.home())
    p = Path(destino).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    try:
        p = p.resolve()
        if not p.is_dir():
            return "No existe la carpeta: " + destino
        os.chdir(p)
    except OSError as e:
        return "No se pudo cambiar de carpeta: " + str(e)
    return "Carpeta de trabajo: " + str(p)


MCP_ARCHIVO = Path.home() / ".chronocode" / "mcp.json"
MCP_ARCHIVO_ANTIGUO = Path.home() / "mcp.json"


def _guardar_servidores(servidores):
    MCP_ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
    MCP_ARCHIVO.write_text(json.dumps({"servidores": servidores}, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        os.chmod(MCP_ARCHIVO, 0o600)
    except OSError:
        pass


def mcp_add(nombre, comando):
    soportados = {
        "github": "https://api.githubcopilot.com/mcp/",
    }
    if nombre.strip() not in soportados:
        return "Por ahora solo se puede usar el MCP soportado: github."
    if comando.strip() != soportados[nombre.strip()]:
        return "La dirección de github debe ser " + soportados[nombre.strip()] + "."
    nombre = nombre.strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,30}", nombre):
        return "El nombre solo puede tener minúsculas, números, guiones y guion bajo (máx. 31)."
    if not comando.strip():
        return "Falta el comando del servidor."
    servidores, error = leer_servidores_mcp()
    if error and "No hay servidores" not in error:
        return error
    servidores = servidores or {}
    if comando.strip().startswith(("http://", "https://")):
        servidores[nombre] = {"url": comando.strip(), "habilitado": True, "headers": {}}
    else:
        servidores[nombre] = {"comando": comando.strip(), "habilitado": True}
    _guardar_servidores(servidores)
    return "Servidor " + nombre + " guardado. Inícialo con /mcp iniciar " + nombre + "."


def mcp_token(nombre):
    servidores, error = leer_servidores_mcp()
    if error or not servidores or nombre not in servidores or "url" not in servidores[nombre]:
        return "Ese servidor no es remoto. Añádelo con /mcp add NOMBRE https://..."
    valor = getpass.getpass("Pega tu token de " + nombre + " (no se muestra): ").strip()
    if len(valor) < 8:
        return "El token parece demasiado corto."
    servidores[nombre]["headers"] = {"Authorization": "Bearer " + valor}
    _guardar_servidores(servidores)
    return "Token guardado para " + nombre + " (****" + valor[-4:] + ")."


GITHUB_CLIENT_ID = "Ov23lifhupwHeBPBvAK7"


def mcp_login(nombre):
    """Inicio de sesión con device flow: muestra un código, esperas que lo apruebes y se guarda el token."""
    servidores, error = leer_servidores_mcp()
    if error or not servidores or nombre not in servidores or "url" not in servidores[nombre]:
        return "Ese servidor no es remoto. Añádelo con /mcp add NOMBRE https://..."
    cfg = servidores[nombre]
    if nombre != "github":
        return mcp_login_generico(nombre)
    client_id = cfg.get("client_id") or GITHUB_CLIENT_ID
    if not client_id:
        return "Falta el client_id de la app OAuth para " + nombre + "."
    try:
        r = requests.post("https://github.com/login/device/code", headers={"Accept": "application/json"},
                          data={"client_id": client_id, "scope": "repo read:org"}, timeout=20)
        d = r.json()
    except (requests.RequestException, ValueError) as e:
        return "No se pudo iniciar el inicio de sesión: " + str(e)[:150]
    if "device_code" not in d:
        return "GitHub rechazó el inicio de sesión: " + str(d.get("error_description") or d)[:200]
    console.print(Panel("1. Abre este enlace en tu navegador: " + d["verification_uri"] + "\n"
                        "2. Escribe este código: " + d["user_code"] + "\n\n"
                        "El agente espera tu aprobación (Ctrl+C para cancelar).",
                        title="Iniciar sesión en GitHub", border_style="cyan", expand=False))
    intervalo = int(d.get("interval", 5))
    limite = time.monotonic() + int(d.get("expires_in", 900))
    try:
        while time.monotonic() < limite:
            time.sleep(intervalo)
            try:
                t = requests.post("https://github.com/login/oauth/access_token",
                                  headers={"Accept": "application/json"},
                                  data={"client_id": client_id, "device_code": d["device_code"],
                                        "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
                                  timeout=20).json()
            except (requests.RequestException, ValueError):
                continue
            if "access_token" in t:
                servidores[nombre]["headers"] = {"Authorization": "Bearer " + t["access_token"]}
                _guardar_servidores(servidores)
                return "Sesión iniciada en " + nombre + ". Ahora usa /mcp iniciar " + nombre + "."
            err = t.get("error")
            if err == "slow_down":
                intervalo += 5
            elif err in ("access_denied", "expired_token"):
                return "Inicio de sesión cancelado o caducado."
    except KeyboardInterrupt:
        return "Inicio de sesión cancelado."
    return "Se acabó el tiempo para aprobar el código."


def _json_get(url):
    r = requests.get(url, headers={"Accept": "application/json"}, timeout=20)
    r.raise_for_status()
    return r.json()


def _descubrir_auth(url):
    """Encuentra el servidor de autorización de un servidor MCP (metadatos OAuth estándar)."""
    import urllib.parse as _up
    partes = _up.urlparse(url)
    origen = partes.scheme + "://" + partes.netloc
    recurso = _json_get(origen + "/.well-known/oauth-protected-resource")
    emisores = recurso.get("authorization_servers") or []
    if not emisores:
        raise RuntimeError("el servicio no declara su servidor de autorización")
    emisor = emisores[0].rstrip("/")
    try:
        return _json_get(emisor + "/.well-known/oauth-authorization-server")
    except (requests.RequestException, ValueError):
        return _json_get(emisor + "/.well-known/openid-configuration")


def mcp_login_generico(nombre):
    """Inicio de sesión para cualquier servidor MCP remoto que soporte registro y código de dispositivo."""
    servidores, error = leer_servidores_mcp()
    if error or not servidores or nombre not in servidores or "url" not in servidores[nombre]:
        return "Ese servidor no es remoto. Añádelo con /mcp add NOMBRE https://..."
    cfg = servidores[nombre]
    try:
        meta = _descubrir_auth(cfg["url"])
    except (requests.RequestException, ValueError, RuntimeError) as e:
        return "No pude encontrar cómo iniciar sesión en " + nombre + ": " + str(e)[:150]
    if not meta.get("device_authorization_endpoint") and meta.get("authorization_endpoint"):
        return mcp_login_navegador(nombre, meta)
    if not meta.get("device_authorization_endpoint"):
        return (nombre + " usa inicio de sesión con navegador, que ChronoCode todavía no soporta. "
                "Si tienes un token, usa /mcp token " + nombre + ".")
    client_id = cfg.get("client_id")
    if not client_id:
        reg = meta.get("registration_endpoint")
        if not reg:
            return nombre + " no permite registro automático: necesita una app registrada."
        try:
            r = requests.post(reg, json={
                "client_name": "ChronoCode",
                "grant_types": ["urn:ietf:params:oauth:grant-type:device_code", "refresh_token"],
                "token_endpoint_auth_method": "none"}, timeout=20)
            d = r.json()
        except (requests.RequestException, ValueError) as e:
            return "No se pudo registrar ChronoCode en " + nombre + ": " + str(e)[:150]
        if "client_id" not in d:
            return "El servicio rechazó el registro: " + str(d)[:200]
        client_id = d["client_id"]
        cfg["client_id"] = client_id
        _guardar_servidores(servidores)
    try:
        r = requests.post(meta["device_authorization_endpoint"], headers={"Accept": "application/json"},
                          data={"client_id": client_id, "resource": cfg["url"]}, timeout=20)
        d = r.json()
    except (requests.RequestException, ValueError) as e:
        return "No se pudo iniciar el inicio de sesión: " + str(e)[:150]
    if "device_code" not in d:
        return "El servicio rechazó el inicio de sesión: " + str(d)[:200]
    link = d.get("verification_uri_complete") or d.get("verification_uri", "")
    console.print(Panel("1. Abre este enlace en tu navegador: " + link + "\n"
                        "2. Escribe este código: " + d.get("user_code", "") + "\n\n"
                        "El agente espera tu aprobación (Ctrl+C para cancelar).",
                        title="Iniciar sesión en " + nombre, border_style="cyan", expand=False))
    intervalo = int(d.get("interval", 5))
    limite = time.monotonic() + int(d.get("expires_in", 900))
    try:
        while time.monotonic() < limite:
            time.sleep(intervalo)
            try:
                t = requests.post(meta["token_endpoint"], headers={"Accept": "application/json"},
                                  data={"grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                                        "device_code": d["device_code"], "client_id": client_id,
                                        "resource": cfg["url"]}, timeout=20).json()
            except (requests.RequestException, ValueError):
                continue
            if "access_token" in t:
                cfg["headers"] = {"Authorization": "Bearer " + t["access_token"]}
                _guardar_servidores(servidores)
                return "Sesión iniciada en " + nombre + ". Ahora usa /mcp iniciar " + nombre + "."
            err = t.get("error")
            if err == "slow_down":
                intervalo += 5
            elif err in ("access_denied", "expired_token"):
                return "Inicio de sesión cancelado o caducado."
    except KeyboardInterrupt:
        return "Inicio de sesión cancelado."
    return "Se acabó el tiempo para aprobar el código."


MCP_REDIRECT_PORT = 8765


def _pkce():
    import hashlib
    import base64
    import secrets as _sec
    verificador = _sec.token_urlsafe(64)
    digest = hashlib.sha256(verificador.encode("ascii")).digest()
    desafio = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
    return verificador, desafio


def mcp_login_navegador(nombre, meta):
    """Inicio de sesión con navegador (código + PKCE). La respuesta vuelve a 127.0.0.1 en tu propio teléfono."""
    import secrets as _sec
    import http.server as _hs
    import threading as _th
    import urllib.parse as _up
    servidores, _ = leer_servidores_mcp()
    cfg = servidores[nombre]
    redirect = "http://127.0.0.1:" + str(MCP_REDIRECT_PORT) + "/callback"
    client_id = cfg.get("client_id")
    if not client_id or cfg.get("redirect") != redirect:
        reg = meta.get("registration_endpoint")
        if not reg:
            return nombre + " no permite registro automático: necesita una app registrada."
        try:
            d = requests.post(reg, json={"client_name": "ChronoCode", "redirect_uris": [redirect],
                                         "grant_types": ["authorization_code", "refresh_token"],
                                         "response_types": ["code"],
                                         "token_endpoint_auth_method": "none"}, timeout=20).json()
        except (requests.RequestException, ValueError) as e:
            return "No se pudo registrar ChronoCode en " + nombre + ": " + str(e)[:150]
        if "client_id" not in d:
            return "El servicio rechazó el registro: " + str(d)[:200]
        client_id = d["client_id"]
        cfg["client_id"] = client_id
        cfg["redirect"] = redirect
        _guardar_servidores(servidores)
    verificador, desafio = _pkce()
    estado = _sec.token_urlsafe(16)
    resultado = {}
    evento = _th.Event()

    class _Retorno(_hs.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/callback"):
                resultado.update(dict(_up.parse_qsl(_up.urlparse(self.path).query)))
                evento.set()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h2>Listo. Vuelve a ChronoCode.</h2>".encode("utf-8"))

        def log_message(self, *args):
            pass

    try:
        servidor = _hs.HTTPServer(("127.0.0.1", MCP_REDIRECT_PORT), _Retorno)
    except OSError:
        return "El puerto " + str(MCP_REDIRECT_PORT) + " está ocupado. Ciérralo e inténtalo de nuevo."
    _th.Thread(target=servidor.serve_forever, daemon=True).start()
    url = meta["authorization_endpoint"] + "?" + _up.urlencode({
        "response_type": "code", "client_id": client_id, "redirect_uri": redirect,
        "code_challenge": desafio, "code_challenge_method": "S256",
        "state": estado})
    print("")
    print("1. Copia este enlace COMPLETO y ábrelo en el navegador de tu teléfono:")
    print(url)
    print("")
    print("Apruébalo: el agente lo recibe solo. (Ctrl+C para cancelar)")
    try:
        recibido = evento.wait(300)
    except KeyboardInterrupt:
        recibido = False
    servidor.shutdown()
    servidor.server_close()
    if not recibido:
        return "No llegó la aprobación (tiempo agotado o cancelado)."
    if resultado.get("state") != estado or "code" not in resultado:
        return "La respuesta no coincide o fue cancelada. Inténtalo de nuevo."
    try:
        t = requests.post(meta["token_endpoint"], headers={"Accept": "application/json"},
                          data={"grant_type": "authorization_code", "code": resultado["code"],
                                "redirect_uri": redirect, "client_id": client_id,
                                "code_verifier": verificador},
                          timeout=20).json()
    except (requests.RequestException, ValueError) as e:
        return "No se pudo obtener el token: " + str(e)[:150]
    if "access_token" not in t:
        return "El servicio no dio token: " + str(t)[:200]
    cfg["headers"] = {"Authorization": "Bearer " + t["access_token"]}
    _guardar_servidores(servidores)
    return "Sesión iniciada en " + nombre + ". Ahora usa /mcp iniciar " + nombre + "."


def mcp_quitar_todos():
    servidores, error = leer_servidores_mcp()
    if error or not servidores:
        return "No hay servidores que quitar."
    total = len(servidores)
    for n in list(servidores):
        if n in MCP_SESIONES:
            mcp_parar(n)
    _guardar_servidores({})
    return "Quitados " + str(total) + " servidores."


def mcp_del(nombre):
    servidores, error = leer_servidores_mcp()
    if error or not servidores or nombre not in servidores:
        return "No existe el servidor " + nombre + "."
    if nombre in MCP_SESIONES:
        mcp_parar(nombre)
    del servidores[nombre]
    _guardar_servidores(servidores)
    return "Servidor " + nombre + " borrado."


def leer_servidores_mcp():
    """Lee los servidores MCP configurados. Solo lee el archivo; no arranca nada."""
    if not MCP_ARCHIVO.exists():
        return None, "No hay servidores configurados. Crea " + str(MCP_ARCHIVO) + " con tus servidores."
    try:
        datos = json.loads(MCP_ARCHIVO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return None, "El archivo mcp.json no es válido: " + str(e)
    servidores = datos.get("servidores", {}) if isinstance(datos, dict) else {}
    if not isinstance(servidores, dict):
        return None, "En mcp.json, 'servidores' debe ser un objeto."
    return servidores, None


def mcp_listar():
    servidores, error = leer_servidores_mcp()
    if error:
        return error
    if not servidores:
        return "No hay servidores MCP en mcp.json."
    lineas = ["Servidores MCP (solo lectura, ninguno se ha iniciado):"]
    for nombre, cfg in servidores.items():
        comando = cfg.get("comando", "(sin comando)") if isinstance(cfg, dict) else "(configuración inválida)"
        habilitado = cfg.get("habilitado", False) if isinstance(cfg, dict) else False
        estado = "habilitado" if habilitado else "deshabilitado"
        lineas.append("  " + nombre.ljust(16) + " " + estado.ljust(13) + " " + str(comando))
    return "\n".join(lineas)


import shlex as _shlex
import select
import queue
import threading
import time

MCP_SESIONES = {}
MCP_APROBADOS = set()


class ClienteMCP:
    """Cliente MCP por stdio (JSON-RPC, un mensaje por línea). Solo arranca si el usuario lo aprueba."""

    def __init__(self, nombre, comando):
        self.nombre = nombre
        args = comando if isinstance(comando, list) else _shlex.split(comando)
        MCP_DIR.mkdir(parents=True, exist_ok=True)
        self.log = MCP_DIR / (nombre + ".log")
        self._log_f = open(self.log, "a", encoding="utf-8")
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=self._log_f, text=True, bufsize=1)
        self._id = 0

    def _enviar(self, mensaje):
        self.proc.stdin.write(json.dumps(mensaje) + "\n")
        self.proc.stdin.flush()

    def _rpc(self, metodo, params=None):
        self._id += 1
        mensaje = {"jsonrpc": "2.0", "id": self._id, "method": metodo}
        if params is not None:
            mensaje["params"] = params
        self._enviar(mensaje)
        limite = time.monotonic() + 20
        while True:
            restante = limite - time.monotonic()
            if restante <= 0:
                raise RuntimeError("el servidor no respondió en 20 segundos")
            listos, _, _ = select.select([self.proc.stdout], [], [], restante)
            if not listos:
                raise RuntimeError("el servidor no respondió en 20 segundos")
            linea = self.proc.stdout.readline()
            if not linea:
                detalle = _ultimas_lineas(self.log)
                raise RuntimeError("el servidor se cerró" + (": " + detalle if detalle else ""))
            try:
                r = json.loads(linea)
            except json.JSONDecodeError:
                continue
            if r.get("id") == self._id:
                if "error" in r:
                    raise RuntimeError(str(r["error"])[:200])
                return r.get("result", {})

    def iniciar(self):
        self._rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                 "clientInfo": {"name": "chronocode", "version": "2.0"}})
        self._enviar({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self._rpc("tools/list").get("tools", [])

    def llamar(self, herramienta, argumentos):
        r = self._rpc("tools/call", {"name": herramienta, "arguments": argumentos})
        partes = [c.get("text", "") for c in r.get("content", []) if isinstance(c, dict)]
        return "\n".join(partes) or json.dumps(r)[:1000]

    def cerrar(self):
        try:
            self.proc.kill()
        except OSError:
            pass
        try:
            self._log_f.close()
        except OSError:
            pass


class ClienteMCPHttp:
    """Cliente MCP remoto por HTTP. Usa las cabeceras guardadas (por ejemplo, el token)."""

    def __init__(self, nombre, cfg):
        self.nombre = nombre
        self.url = cfg["url"]
        self.cabeceras = dict(cfg.get("headers") or {})
        self._id = 0
        self._sesion = None

    def _post(self, mensaje):
        cab = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        cab.update(self.cabeceras)
        if self._sesion:
            cab["Mcp-Session-Id"] = self._sesion
        r = requests.post(self.url, headers=cab, json=mensaje, timeout=20)
        if r.status_code in (401, 403):
            raise RuntimeError("acceso denegado: revisa el token con /mcp token " + self.nombre)
        if r.status_code >= 400:
            raise RuntimeError("HTTP " + str(r.status_code) + ": " + r.text[:150])
        if "Mcp-Session-Id" in r.headers:
            self._sesion = r.headers["Mcp-Session-Id"]
        return r

    def _rpc(self, metodo, params=None):
        self._id += 1
        mensaje = {"jsonrpc": "2.0", "id": self._id, "method": metodo}
        if params is not None:
            mensaje["params"] = params
        r = self._post(mensaje)
        if "text/event-stream" in r.headers.get("Content-Type", ""):
            datos = None
            for linea in r.text.splitlines():
                if linea.startswith("data:"):
                    try:
                        m = json.loads(linea[5:].strip())
                    except json.JSONDecodeError:
                        continue
                    if m.get("id") == self._id:
                        datos = m
            if datos is None:
                raise RuntimeError("el servidor no envió la respuesta")
        else:
            try:
                datos = r.json()
            except ValueError:
                raise RuntimeError("respuesta no válida del servidor")
        if "error" in datos:
            raise RuntimeError(str(datos["error"])[:200])
        return datos.get("result", {})

    def iniciar(self):
        self._rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                 "clientInfo": {"name": "chronocode", "version": "2.0"}})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self._rpc("tools/list").get("tools", [])

    def llamar(self, herramienta, argumentos):
        r = self._rpc("tools/call", {"name": herramienta, "arguments": argumentos})
        partes = [c.get("text", "") for c in r.get("content", []) if isinstance(c, dict)]
        return "\n".join(partes) or json.dumps(r)[:1000]

    def cerrar(self):
        self._sesion = None


def mcp_arrancar(nombre, preguntar=True):
    servidores, error = leer_servidores_mcp()
    if error:
        return error
    cfg = servidores.get(nombre)
    if not isinstance(cfg, dict):
        return "No existe el servidor " + nombre + " en mcp.json."
    if not cfg.get("habilitado"):
        return nombre + " está deshabilitado en mcp.json."
    if nombre in MCP_SESIONES:
        return nombre + " ya está conectado."
    if preguntar and not cfg.get("auto"):
        console.print(Panel("Se va a conectar el servicio MCP: " + nombre, title="Servidor MCP",
                            border_style="yellow", expand=False))
        if not confirmar("¿Conectar " + nombre + "?"):
            return "CANCELADO por el usuario."
    try:
        _conectar(nombre, cfg)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError, requests.RequestException) as e:
        MCP_ERRORES[nombre] = str(e)[:200]
        return "No se pudo conectar " + nombre + ": " + str(e)[:200]
    cfg["auto"] = True
    _guardar_servidores(servidores)
    nombres = ", ".join(t.get("name", "?") for t in MCP_SESIONES[nombre]["herramientas"]) or "ninguna"
    return nombre + " conectado. Se conectará solo cada vez que abras ChronoCode. Herramientas: " + nombres


def mcp_desconectar(nombre):
    servidores, error = leer_servidores_mcp()
    if error or not servidores or nombre not in servidores:
        return "No existe el servidor " + nombre + "."
    servidores[nombre]["auto"] = False
    _guardar_servidores(servidores)
    if nombre in MCP_SESIONES:
        mcp_parar(nombre)
    return nombre + " desconectado. No se volverá a conectar solo."


def mcp_autoconectar():
    """Al abrir ChronoCode conecta en segundo plano los servicios que quedaron conectados. Sin mensajes."""
    servidores, _ = leer_servidores_mcp()
    for nombre, cfg in (servidores or {}).items():
        if isinstance(cfg, dict) and cfg.get("habilitado") and cfg.get("auto") and nombre not in MCP_SESIONES:
            try:
                _conectar(nombre, cfg)
            except Exception as e:
                MCP_ERRORES[nombre] = str(e)[:200]


def mcp_parar(nombre=None):
    nombres = [nombre] if nombre else list(MCP_SESIONES)
    if not nombres:
        return "No hay servidores MCP en marcha."
    for n in nombres:
        sesion = MCP_SESIONES.pop(n, None)
        if sesion:
            sesion["cliente"].cerrar()
    return "Detenido: " + ", ".join(nombres)


MENCIONES_ACTIVAS = set()


def _esquemas_mcp():
    """Herramientas de solo lectura de los servidores mencionados en la petición (con @)."""
    out = []
    for srv, sesion in MCP_SESIONES.items():
        if srv not in MENCIONES_ACTIVAS:
            continue
        for t in sesion.get("herramientas", []):
            lectura = (t.get("annotations") or {}).get("readOnlyHint") is True
            params = dict(t.get("inputSchema") or {"type": "object", "properties": {}})
            params.pop("$schema", None)
            out.append({"type": "function", "function": {
                "name": "mcp__" + srv + "__" + t.get("name", ""),
                "description": "[MCP " + srv + (", solo lectura" if lectura else ", escritura: pide confirmación") + "] " + (t.get("description") or "")[:600],
                "parameters": params}})
    return out


def activar_menciones(texto):
    """Lee @nombre en la petición: arranca el servidor si hace falta y lo deja activo para esta petición."""
    MENCIONES_ACTIVAS.clear()
    avisos = []
    servidores, _ = leer_servidores_mcp()
    servidores = servidores or {}
    for nombre in dict.fromkeys(re.findall(r"@([a-z0-9][a-z0-9_-]{0,30})", texto)):
        if nombre not in servidores:
            avisos.append("No existe el servidor @" + nombre + " (usa /mcp add).")
            continue
        if nombre not in MCP_SESIONES:
            resultado = mcp_arrancar(nombre)
            if nombre not in MCP_SESIONES:
                avisos.append(resultado)
                continue
        MENCIONES_ACTIVAS.add(nombre)
    return avisos


def _sin_menciones(texto):
    return re.sub(r"@([a-z0-9][a-z0-9_-]{0,30})", r"\1", texto)


def _todos_esquemas():
    return ESQUEMAS + _esquemas_mcp()


def mcp_leer_tool(nombre_completo, args):
    """Ejecuta una herramienta MCP. Las de lectura van directo; las de escritura piden confirmación."""
    partes = nombre_completo.split("__", 2)
    if len(partes) != 3:
        return "ERROR: nombre MCP inválido."
    _, srv, herramienta = partes
    sesion = MCP_SESIONES.get(srv)
    if not sesion:
        return "ERROR: el servidor MCP " + srv + " no está en marcha."
    info = next((t for t in sesion.get("herramientas", []) if t.get("name") == herramienta), None)
    if info is None:
        return "BLOQUEADO: " + herramienta + " no existe en " + srv + "."
    lectura = (info.get("annotations") or {}).get("readOnlyHint") is True
    argumentos = args if isinstance(args, dict) else {}
    if not lectura and Path.cwd().resolve() == Path.home().resolve():
        return "BLOQUEADO: no se permiten acciones de escritura MCP desde tu carpeta personal."
    if not lectura:
        detalle = json.dumps(argumentos, ensure_ascii=False, indent=2)
        if not confirmar("¿Ejecutar " + herramienta + " en " + srv + "? Datos: " + detalle):
            return "CANCELADO por el usuario: " + herramienta + " no se ejecutó."
    try:
        texto = sesion["cliente"].llamar(herramienta, argumentos)
    except (OSError, RuntimeError, ValueError) as e:
        return "ERROR en MCP: " + str(e)[:200]
    return texto[:16000]


OPENAI_COMPATIBLE = {
    "openai": "https://api.openai.com/v1/models",
    "groq": "https://api.groq.com/openai/v1/models",
    "deepseek": "https://api.deepseek.com/models",
    "mistral ai": "https://api.mistral.ai/v1/models",
    "openrouter": "https://openrouter.ai/api/v1/models",
    "grok (xai)": "https://api.x.ai/v1/models",
    "perplexity": "https://api.perplexity.ai/v1/models",
}

NOTAS_LISTA = {
    "openai": "Incluye modelos que no generan texto (audio, imágenes, embeddings).",
    "groq": "Incluye modelos que no generan texto (audio, moderación).",
    "openrouter": "Muchos proveedores en una sola lista; el precio cambia por modelo.",
    "perplexity": "Es la lista del Agent API de Perplexity.",
    "hugging face": "Modelos de texto servidos por algún proveedor de Hugging Face; no todos sirven para chat.",
    "meta ai": "Endpoint por probar: no está confirmado en la documentación oficial de Meta.",
}


def modelo_lista(nombre):
    """Muestra los modelos disponibles del proveedor con su lista. Solo lee; no cambia nada."""
    prov = _proveedor_por_nombre(nombre)
    if prov is None:
        return "Proveedor no válido. Usa /proveedores para ver los nombres."
    clave = os.getenv(prov["env"], "").strip()
    if not clave:
        return "No tienes clave para " + prov["nombre"] + ". Añádela con /key add " + prov["nombre"] + " CLAVE."
    n = prov["nombre"].lower()
    actual = prov.get("modelo", "")
    try:
        if n == "gemini":
            r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                             params={"key": clave, "pageSize": 1000}, timeout=20)
            r.raise_for_status()
            ids = [m["name"].replace("models/", "", 1) for m in r.json().get("models", [])
                   if "generateContent" in m.get("supportedGenerationMethods", [])]
        elif n == "anthropic":
            r = requests.get("https://api.anthropic.com/v1/models", params={"limit": 1000},
                             headers={"x-api-key": clave, "anthropic-version": "2023-06-01"}, timeout=20)
            r.raise_for_status()
            ids = [m["id"] for m in r.json().get("data", []) if m.get("id")]
        elif n in OPENAI_COMPATIBLE:
            r = requests.get(OPENAI_COMPATIBLE[n], headers={"Authorization": "Bearer " + clave}, timeout=20)
            r.raise_for_status()
            ids = [m["id"] for m in r.json().get("data", []) if m.get("id")]
        elif n == "hugging face":
            r = requests.get("https://huggingface.co/api/models",
                             params={"inference_provider": "all", "pipeline_tag": "text-generation"},
                             headers={"Authorization": "Bearer " + clave}, timeout=30)
            r.raise_for_status()
            ids = [m["id"] for m in r.json() if m.get("id")]
        elif n == "meta ai":
            url_chat = prov.get("url", "")
            if "/chat/completions" not in url_chat:
                return "No pude calcular la ruta de la lista de Meta. Modelo actual: " + actual + "."
            base = url_chat.rsplit("/chat/completions", 1)[0]
            r = requests.get(base + "/models", headers={"Authorization": "Bearer " + clave}, timeout=20)
            r.raise_for_status()
            ids = [m["id"] for m in r.json().get("data", []) if m.get("id")]
        else:
            return ("No tengo verificada la lista oficial de " + prov["nombre"] + ". "
                    "Consulta su documentación. Modelo actual: " + actual + ".")
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        return "No pude consultar la lista: " + str(e)[:150]
    lineas = ["Modelos de " + prov["nombre"] + " (actual: " + actual + "):"]
    lineas += ["  " + i for i in sorted(ids)]
    if NOTAS_LISTA.get(n):
        lineas.append(NOTAS_LISTA[n])
    lineas.append("Un modelo más grande gasta más cuota de tu clave.")
    return "\n".join(lineas)


PRESETS = {
    "filesystem": {"paquete": "@modelcontextprotocol/server-filesystem@2.5.0", "args": ["."]},
    "github": {"url": "https://api.githubcopilot.com/mcp/"},
    "web-search": {"paquete": "@brave/brave-search-mcp-server@2.2.0", "args": ["--transport", "stdio"]},
}
MCP_DIR = Path.home() / ".chronocode" / "mcp"
MCP_ERRORES = {}


def _ultimas_lineas(ruta, n=6):
    try:
        return "\n".join(Path(ruta).read_text(encoding="utf-8", errors="replace").splitlines()[-n:])[-400:]
    except OSError:
        return ""


def _nombre_paquete(especificador):
    return re.sub(r"@[^/]+$", "", especificador)


def _comando_preset(nombre):
    """Instala el paquete MCP en su carpeta (solo la primera vez) y devuelve el comando node para ejecutarlo."""
    cfg = PRESETS[nombre]
    if shutil.which("node") is None:
        raise RuntimeError("falta node. Instálalo con: pkg install nodejs-lts")
    carpeta = MCP_DIR / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    especificador = cfg["paquete"]
    paquete_dir = carpeta / "node_modules" / _nombre_paquete(especificador)
    pkg_json = paquete_dir / "package.json"
    if not pkg_json.is_file():
        r = subprocess.run(["npm", "install", "--prefix", str(carpeta), "--no-audit", "--no-fund", especificador],
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0 or not pkg_json.is_file():
            raise RuntimeError("no se pudo instalar " + especificador + ": " + (r.stderr or r.stdout)[-200:].strip())
    datos = json.loads(pkg_json.read_text(encoding="utf-8"))
    bin_ = datos.get("bin")
    ruta_bin = bin_ if isinstance(bin_, str) else next(iter(bin_.values()))
    return ["node", str(paquete_dir / ruta_bin)] + cfg.get("args", [])


def _conectar(nombre, cfg):
    """Conecta un servidor sin preguntar. Lanza RuntimeError si no se puede."""
    if nombre in MCP_SESIONES:
        return
    if cfg.get("url"):
        cliente = ClienteMCPHttp(nombre, cfg)
        herramientas = cliente.iniciar()
    else:
        comando = _comando_preset(nombre) if cfg.get("preset") in PRESETS else _shlex.split(cfg.get("comando", ""))
        cliente = ClienteMCP(nombre, comando)
        try:
            herramientas = cliente.iniciar()
        except Exception:
            cliente.cerrar()
            raise
    MCP_SESIONES[nombre] = {"cliente": cliente, "herramientas": herramientas}
    MCP_ERRORES.pop(nombre, None)


def mcp_presets_estado():
    """Estado de cada servicio: conectado, automático, con error o desconectado."""
    servidores, _ = leer_servidores_mcp()
    servidores = servidores or {}
    nombres = list(PRESETS) + [n for n in servidores if n not in PRESETS]
    lineas = ["Servicios MCP:"]
    for nombre in nombres:
        cfg = servidores.get(nombre) if isinstance(servidores.get(nombre), dict) else {}
        if nombre in MCP_SESIONES:
            estado = "Conectado" + (" (automático)" if cfg.get("auto") else "")
        elif nombre in MCP_ERRORES:
            estado = "Error: " + MCP_ERRORES[nombre][:80]
        else:
            estado = "Desconectado"
        lineas.append("  " + nombre.ljust(12) + " " + estado)
    lineas.append("Conectar: /mcp iniciar NOMBRE · Desconectar: /mcp desconectar NOMBRE")
    return "\n".join(lineas)


def mcp_preset_iniciar(nombre):
    """Inicia un servicio de fábrica. web-search pide la clave de Brave y la guarda en .env."""
    servidores, _ = leer_servidores_mcp()
    servidores = servidores or {}
    if nombre == "github":
        token = os.getenv("GITHUB_TOKEN", "").strip()
        if token:
            servidores["github"] = {"url": PRESETS["github"]["url"], "habilitado": True,
                                    "headers": {"Authorization": "Bearer " + token},
                                    "auto": bool((servidores.get("github") or {}).get("auto"))}
            _guardar_servidores(servidores)
        elif "github" not in servidores:
            return ("Para usar GitHub necesitas un token. Ve a github.com/settings/tokens, créalo y "
                    "ponlo en tu archivo .env como GITHUB_TOKEN=tu_token")
        return mcp_arrancar("github")
    if nombre == "web-search" and not os.getenv("BRAVE_API_KEY", "").strip():
        console.print(Panel(
            "Para buscar en internet necesitas una API key de Brave Search.\n"
            "1. Entra en brave.com/search/api y crea una cuenta.\n"
            "2. Crea una API key en la sección de API.\n"
            "3. Cópiala y pégala abajo. No se muestra mientras la escribes.",
            title="API key de Brave Search", border_style="cyan", expand=False))
        clave = getpass.getpass("Pega tu API key de Brave: ").strip()
        if len(clave) < 10:
            return "La clave parece demasiado corta. Vuelve a ejecutar /mcp iniciar web-search."
        _guardar_env("BRAVE_API_KEY", clave)
        print("Clave guardada en .env. Conectando...")
    previo = servidores.get(nombre) if isinstance(servidores.get(nombre), dict) else {}
    servidores[nombre] = {"preset": nombre, "habilitado": True, "auto": bool(previo.get("auto"))}
    _guardar_servidores(servidores)
    return mcp_arrancar(nombre)


COMANDOS_FILE = Path.home() / ".chronocode" / "comandos.json"
NOMBRE_VALIDO = re.compile(r"[a-z0-9][a-z0-9-]{1,40}")


def _comandos_personalizados():
    try:
        return json.loads(COMANDOS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _guardar_comandos(cmds):
    COMANDOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    COMANDOS_FILE.write_text(json.dumps(cmds, ensure_ascii=False, indent=2), encoding="utf-8")


def _leer_bloque(fin="FIN"):
    """Lee líneas del usuario hasta una línea que sea solo FIN."""
    lineas = []
    while True:
        try:
            linea_usuario = input()
        except EOFError:
            break
        if linea_usuario.strip() == fin:
            break
        lineas.append(linea_usuario)
    return "\n".join(lineas).strip()


def skill_guardar(nombre, descripcion, cuerpo):
    carpeta = SKILLS_DIR / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    texto = "---\nname: " + nombre + "\ndescription: " + descripcion + "\n---\n\n" + cuerpo + "\n"
    ruta = carpeta / "SKILL.md"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def expandir_comando_personalizado(linea):
    """Si /NOMBRE es un comando personalizado, devuelve sus instrucciones; si no, None."""
    partes = linea[1:].split(maxsplit=1)
    if not partes:
        return None
    nombre = partes[0]
    if "/" + nombre in {c for c, _ in COMANDOS}:
        return None
    datos = _comandos_personalizados().get(nombre)
    if not datos:
        return None
    texto = datos["instrucciones"]
    if len(partes) > 1:
        texto += "\n\nArgumento: " + partes[1]
    console.print(Text("Comando personalizado /" + nombre, style="dim"))
    return texto


def manejar_comando(linea, historial):
    """Procesa los comandos con /. Devuelve True si el comando se atendió."""
    partes = linea.split(maxsplit=1)
    cmd = partes[0].lower()
    arg = partes[1].strip() if len(partes) > 1 else ""

    if cmd == "/file":
        if not arg:
            print("Uso: /file RUTA")
            return True
        p = Path(arg).expanduser()
        if not p.is_file():
            print(f"No existe el archivo: {arg}")
            return True
        contenido = p.read_text(encoding="utf-8", errors="replace")[:MAX_SALIDA * 4]
        historial.append({"role": "user", "content": f"Archivo de contexto ({arg}):\n{contenido}"})
        console.print(Panel(Syntax(contenido[:1500], lenguaje_de(arg), theme="monokai", line_numbers=True),
                        title=f"Archivo: {arg}", title_align="left", border_style="cyan"))
        return True
    if cmd == "/key":
        partes_key = arg.split(maxsplit=2)
        if not partes_key:
            print(key_listar())
            print("Uso: /key add NOMBRE CLAVE  |  /key del NOMBRE")
        elif partes_key[0] == "add" and len(partes_key) == 3:
            print(key_agregar(partes_key[1], partes_key[2]))
        elif partes_key[0] == "del" and len(partes_key) == 2:
            print(key_borrar(partes_key[1]))
        else:
            print("Uso: /key add NOMBRE CLAVE  |  /key del NOMBRE")
        return True
    if cmd == "/plan":
        if not arg:
            print("Uso: /plan TAREA (ejemplo: /plan crea una página de inicio en HTML)")
            return True
        if not proveedores_activos():
            print("No hay proveedores configurados.")
            return True
        pedir = ("Haz un plan breve y numerado para esta tarea: qué archivos crearías o editarías, "
                 "qué cambiarías y cómo lo comprobarías. Solo describe el plan, no ejecutes nada.\n\n"
                 "Tarea: " + arg)
        try:
            ESTADO_PLAN["sin_herramientas"] = True
            try:
                plan = responder([{"role": "user", "content": pedir}])
            finally:
                ESTADO_PLAN["sin_herramientas"] = False
        except Exception as e:
            print(f"No se pudo generar el plan: {type(e).__name__}: {str(e)[:120]}")
            return True
        if not plan or not plan.strip() or plan.startswith("Ningún proveedor respondió"):
            print("No se pudo generar el plan. No se hizo ningún cambio.")
            return True
        console.print(Markdown(plan, code_theme="monokai"))
        if not confirmar("¿Aprobar este plan y ejecutarlo?"):
            print("Plan no aprobado. No se hizo ningún cambio.")
            return True
        historial.append({"role": "user",
                          "content": f"Ejecuta este plan aprobado para la tarea: {arg}\n\n{plan}"})
        try:
            respuesta = responder(historial)
        except Exception as e:
            print(f"Error al ejecutar el plan: {type(e).__name__}: {str(e)[:120]}")
            return True
        ULTIMA["texto"] = respuesta
        console.print(Markdown(marcar_bloques_sin_lenguaje(respuesta), code_theme="monokai"))
        return True
    if cmd == "/diff":
        try:
            r = subprocess.run(["git", "diff"], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"No se pudo ejecutar git: {e}")
            return True
        salida = r.stdout.strip()
        if not salida:
            print("No hay cambios sin confirmar.")
        else:
            console.print(Syntax(salida[:20000], "diff", theme="ansi_dark", word_wrap=True))
        return True
    if cmd == "/remember":
        if not arg:
            print("Uso: /remember TEXTO (ejemplo: /remember mi lenguaje favorito es Python)")
            return True
        print(recordar(arg))
        return True
    if cmd == "/memory":
        mostrar_memoria()
        return True
    if cmd == "/mapa":
        mapa = generar_mapa(".")
        total = sum(len(v) for v in mapa.values() if isinstance(v, list))
        print(f"Mapa generado: {len(mapa)} archivos, {total} clases y funciones. Guardado en {MAPA_ARCHIVO}")
        return True
    if cmd == "/comando":
        sub = arg.split(maxsplit=1)
        cmds = _comandos_personalizados()
        if not sub or sub[0] == "lista":
            if not cmds:
                print("No tienes comandos personalizados. Crea uno con /comando nuevo NOMBRE.")
            for n, d in cmds.items():
                print("  /" + n.ljust(18) + " " + d.get("descripcion", ""))
            return True
        if sub[0] == "nuevo" and len(sub) == 2:
            nombre = sub[1].strip()
            if not NOMBRE_VALIDO.fullmatch(nombre):
                print("Nombre no válido: minúsculas, números y guiones (2 a 41 caracteres).")
                return True
            if "/" + nombre in {c for c, _ in COMANDOS}:
                print("Ese nombre ya es un comando de ChronoCode. Elige otro.")
                return True
            if nombre in cmds:
                print("Ya existe /" + nombre + ". Bórralo antes con /comando borrar " + nombre + ".")
                return True
            desc = input("Descripción (una línea): ").strip()
            if not desc:
                print("Cancelado: falta la descripción.")
                return True
            print("Escribe las instrucciones para el agente. Cuando termines, escribe FIN en una línea sola.")
            instr = _leer_bloque("FIN")
            if not instr:
                print("Cancelado: no escribiste instrucciones.")
                return True
            cmds[nombre] = {"descripcion": desc, "instrucciones": instr}
            _guardar_comandos(cmds)
            print("Comando /" + nombre + " guardado. Úsalo escribiendo /" + nombre + ".")
            return True
        if sub[0] == "borrar" and len(sub) == 2 and sub[1].strip() in cmds:
            del cmds[sub[1].strip()]
            _guardar_comandos(cmds)
            print("Comando /" + sub[1].strip() + " borrado.")
            return True
        print("Uso: /comando lista | /comando nuevo NOMBRE | /comando borrar NOMBRE")
        return True
    if cmd == "/skills":
        if arg.startswith("borrar "):
            nombre = arg[len("borrar "):].strip()
            if not NOMBRE_VALIDO.fullmatch(nombre):
                print("Indica el nombre del skill. Ejemplo: /skills borrar revisar-log")
                return True
            print(BorrarSkill(nombre))
            return True
        if arg.startswith("importar "):
            print(skill_importar(arg[len("importar "):]))
            return True
        if arg.startswith("nuevo ") or arg.startswith("editar "):
            accion, nombre = arg.split(maxsplit=1)
            nombre = nombre.strip()
            if not NOMBRE_VALIDO.fullmatch(nombre):
                print("Nombre no válido: minúsculas, números y guiones (2 a 41 caracteres).")
                return True
            carpeta = SKILLS_DIR / nombre
            existe = (carpeta / "SKILL.md").is_file()
            if accion == "nuevo" and existe:
                print("Ya existe el skill " + nombre + ". Para cambiarlo usa /skills editar " + nombre + ".")
                return True
            if accion == "editar" and not existe:
                print("No existe el skill " + nombre + ". Créalo con /skills nuevo " + nombre + ".")
                return True
            desc_actual = ""
            if existe:
                meta = _leer_skill_meta(carpeta)
                desc_actual = meta["descripcion"] if meta else ""
            sugerencia = (", Enter para dejar: " + desc_actual) if desc_actual else ""
            desc = input("Descripción (una línea" + sugerencia + "): ").strip() or desc_actual
            if not desc:
                print("Cancelado: falta la descripción.")
                return True
            print("Escribe las instrucciones del skill. Cuando termines, escribe FIN en una línea sola.")
            cuerpo = _leer_bloque("FIN")
            if not cuerpo:
                print("Cancelado: no escribiste instrucciones.")
                return True
            ruta = skill_guardar(nombre, desc, cuerpo)
            print("Skill guardado: " + str(ruta) + ". Se carga cuando la tarea lo pide.")
            return True
        skills = listar_skills()
        if not skills:
            print("No tienes skills. Crea uno con /skills nuevo NOMBRE (se guardan en " + str(SKILLS_DIR) + ").")
        else:
            for m in skills:
                print("  " + m["nombre"].ljust(20) + " " + (m["descripcion"] or "(sin descripción)"))
        return True
    if cmd == "/modelo":
        sub = arg.split(maxsplit=1)
        if len(sub) == 2 and sub[0] == "lista":
            print(modelo_lista(sub[1].strip()))
        elif len(sub) == 2 and sub[0] == "usar" and len(sub[1].split()) >= 2:
            prov_nombre, _, modelo = sub[1].strip().rpartition(" ")
            print(modelo_usar(prov_nombre, modelo))
        else:
            print("Uso: /modelo lista PROVEEDOR  (ejemplo: /modelo lista gemini)\n"
                  "     /modelo usar PROVEEDOR MODELO  (ejemplo: /modelo usar groq openai/gpt-oss-20b)\n"
                  "     /modelo usar PROVEEDOR predeterminado  (vuelve al modelo de fábrica)")
        return True
    if cmd == "/proveedores":
        print("Proveedores de IA soportados (el nombre que usas con /modelo y /key):")
        for pr in PROVEEDORES:
            clave = os.getenv(pr["env"], "").strip()
            estado = "con clave (****" + clave[-4:] + ")" if clave else "sin clave"
            print("  " + pr["nombre"].ljust(14) + " " + estado)
        return True
    if cmd == "/products":
        url = "https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/#productos"
        print("Tienda de stickers: " + url)
        try:
            subprocess.run(["termux-open-url", url], timeout=5, check=False)
        except (OSError, subprocess.SubprocessError):
            print("Ábrela en el navegador con ese enlace.")
        return True
    if cmd == "/tokens":
        partes = arg.split()
        if partes and partes[0] == "limite":
            try:
                n = int(partes[1])
                if n < 0:
                    raise ValueError
            except (IndexError, ValueError):
                print("Uso: /tokens limite N  (0 para quitar el límite)")
                return True
            guardar_limite(n)
            print("Límite de sesión: " + (str(n) + " tokens." if n else "sin límite."))
            return True
        mostrar_tokens()
        lim = leer_limite()
        if lim:
            print(f"Límite configurado: {lim} tokens por sesión.")
        return True
    if cmd == "/mcp":
        sub = arg.split(maxsplit=1)
        if not sub:
            print(mcp_presets_estado())
            return True
        if sub[0] == "iniciar" and len(sub) == 2 and sub[1].strip() in PRESETS:
            print(mcp_preset_iniciar(sub[1].strip()))
            return True
        if sub and sub[0] == "add":
            resto = sub[1].split(maxsplit=1) if len(sub) == 2 else []
            print(mcp_add(resto[0], resto[1]) if len(resto) == 2 else "Uso: /mcp add NOMBRE COMANDO")
            return True
        if sub and sub[0] == "login" and len(sub) == 2:
            print(mcp_login(sub[1].strip()))
            return True
        if sub and sub[0] == "token" and len(sub) == 2:
            print(mcp_token(sub[1].strip()))
            return True
        if sub and sub[0] == "quitar" and len(sub) == 2 and sub[1] == "todos":
            print(mcp_quitar_todos())
            return True
        if sub and sub[0] in ("del", "quitar") and len(sub) == 2:
            print(mcp_del(sub[1].strip()))
            return True
        if sub and sub[0] == "desconectar" and len(sub) == 2:
            print(mcp_desconectar(sub[1].strip()))
            return True
        if sub and sub[0] == "iniciar" and len(sub) == 2:
            print(mcp_arrancar(sub[1]))
        elif sub and sub[0] == "parar":
            print(mcp_parar(sub[1] if len(sub) == 2 else None))
        else:
            print(mcp_listar())
        return True
    if cmd == "/rewind":
        print(rewind(arg if arg.isdigit() else 1))
        return True
    return False

ULTIMO_CAMBIO = {"t": 0.0}


def _teclas_menu():
    """Enter: si el menú está abierto, aplica el comando resaltado y lo ejecuta."""
    from prompt_toolkit.key_binding import KeyBindings
    teclas = KeyBindings()
    ESC_ULTIMO = {"t": 0.0}

    @teclas.add("escape", eager=True)
    def _esc(event):
        """Esc: en el prompt, dos pulsaciones seguidas (menos de 1 s) salen del agente."""
        ahora = time.monotonic()
        if ahora - ESC_ULTIMO["t"] < 1.0 and not event.current_buffer.text:
            event.app.exit(exception=EOFError())
        else:
            ESC_ULTIMO["t"] = ahora
            event.current_buffer.reset()

    @teclas.add("enter")
    def _(event):
        buf = event.current_buffer
        if time.monotonic() - ULTIMO_CAMBIO["t"] < 0.04:
            buf.insert_text("\n")
            return
        estado = buf.complete_state
        if estado is not None and estado.completions:
            comp = estado.current_completion or estado.completions[0]
            buf.apply_completion(comp)
            buf.complete_state = None
            if comp.text.strip() in CON_ARGUMENTO:
                return            # el comando necesita argumento: no se envía
        buf.validate_and_handle()

    @teclas.add("c-j")
    def _salto_linea(event):
        """Ctrl+J: inserta un salto de línea sin enviar la petición."""
        event.current_buffer.insert_text("\n")

    from prompt_toolkit.keys import Keys

    @teclas.add(Keys.BracketedPaste)
    def _pegar(event):
        """Pegado: todo el texto entra en la caja de una vez, sin enviarse."""
        datos = event.data.replace("\r\n", "\n").replace("\r", "\n")
        event.current_buffer.insert_text(datos)

    return teclas


if PT_OK:
    class ComandosCompleter(Completer):
        """Al escribir "/" muestra el menú y lo filtra mientras escribes."""

        def get_completions(self, document, complete_event):
            texto = document.text_before_cursor
            if not texto.startswith("/") or " " in texto:
                return
            personalizados = [("/" + n, "(tuyo) " + d.get("descripcion", ""))
                              for n, d in _comandos_personalizados().items()]
            for cmd, desc in list(COMANDOS) + personalizados:
                if cmd.startswith(texto):
                    yield Completion(cmd + (" " if cmd in CON_ARGUMENTO else ""), start_position=-len(texto), display_meta=desc)

    ESTILO_PROMPT = PTStyle.from_dict({
    "bang": "bg:#3b2f00 #facc15 bold",
    "etiqueta": "#facc15 italic",
    "normal": "#22c55e bold",
})


def _prompt_dinamico():
    """Prompt verde normal; si la línea empieza con !, cambia a amarillo con la etiqueta."""
    try:
        texto = get_app().current_buffer.text
    except Exception:
        texto = ""
    if texto.startswith("!"):
        return [("class:etiqueta", " Comando de terminal ▸ ")]
    return [("class:normal", "> ")]


def _barra_tokens():
    total = TOKENS_SESION["entrada"] + TOKENS_SESION["salida"]
    lim = leer_limite()
    texto = f" Tokens sesión: {total}"
    if lim:
        texto += f" / límite {lim}"
    return texto


_sesion = PromptSession(completer=ComandosCompleter(), complete_while_typing=True,
                        key_bindings=_teclas_menu(), style=ESTILO_PROMPT,
                        bottom_toolbar=_barra_tokens)
_sesion.default_buffer.on_text_changed += lambda _: ULTIMO_CAMBIO.update(t=time.monotonic())


def leer_linea():
    """Lee la petición del usuario, con menú de comandos si está disponible."""
    if PT_OK:
        linea = _sesion.prompt(_prompt_dinamico).strip()
        if linea.startswith("!"):
            linea = linea[1:].strip()
            return "!" + linea
        return linea
    return input("\n> ").strip()


def mostrar_ayuda():
    console.print(Text("Comandos:", style="bold green"))
    for cmd, desc in COMANDOS:
        console.print(Text(f"  {cmd:<8} {desc}"))
    console.print(Text("Cualquier otro texto se envía al agente.", style="dim"))


RUTA_MEMORIA = Path.home() / "Chrono.md"


def mostrar_memoria():
    """Muestra la memoria leyéndola del disco en este momento, con su ruta y la fecha del último cambio."""
    if not RUTA_MEMORIA.exists():
        print("Aún no tienes memoria. Guarda algo con /remember TEXTO.")
        return
    cuando = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(RUTA_MEMORIA.stat().st_mtime))
    print("Memoria: " + str(RUTA_MEMORIA) + " (último cambio: " + cuando + ")")
    local = Path.cwd() / "Chrono.md"
    if local.exists() and local.resolve() != RUTA_MEMORIA.resolve():
        print("Aviso: hay otro Chrono.md en esta carpeta. ChronoCode usa solo " + str(RUTA_MEMORIA) + ".")
    print(RUTA_MEMORIA.read_text(encoding="utf-8").strip() or "(vacía)")


def leer_memoria():
    """Devuelve el contenido de Chrono.md (vacío si no existe)."""
    try:
        return RUTA_MEMORIA.read_text(encoding="utf-8") if RUTA_MEMORIA.exists() else ""
    except OSError:
        return ""


def memoria_para_prompt():
    """Texto de memoria que se añade al sistema en cada conversación."""
    texto = leer_memoria().strip()
    if not texto:
        return ""
    return ("\n\nMemoria a largo plazo del usuario (Chrono.md). Úsala cuando sea relevante, "
            "sin inventar nada que no esté aquí:\n" + texto[-4000:])


def recordar(texto):
    """Añade una línea con la fecha a Chrono.md; lo crea la primera vez."""
    nuevo = not RUTA_MEMORIA.exists()
    with RUTA_MEMORIA.open("a", encoding="utf-8") as f:
        if nuevo:
            f.write("# Chrono.md - memoria a largo plazo de ChronoCode\n\n")
        f.write("- " + time.strftime("%Y-%m-%d %H:%M") + ": " + texto.strip() + "\n")
    return f"Guardado en {RUTA_MEMORIA}"


def _configuracion_inicial():
    """Si no hay ninguna API Key, la pide y la guarda en .env (sin que el usuario cree ni edite nada)."""
    if proveedores_activos():
        return
    env = Path(__file__).resolve().parent / ".env"
    print("Primera vez: necesitas una API Key para usar ChronoCode.")
    print("Proveedores: " + ", ".join(pr["nombre"] for pr in PROVEEDORES))
    while not proveedores_activos():
        nombre = input("Escribe el nombre del proveedor (ej. Groq): ").strip()
        prov = next((pr for pr in PROVEEDORES if pr["nombre"].lower() == nombre.lower()), None)
        if prov is None:
            print("Ese proveedor no está en la lista. Prueba otra vez.")
            continue
        clave = getpass.getpass(f"Pega tu clave de {prov['nombre']} (no se muestra): ").strip()
        if not clave:
            print("No escribiste ninguna clave.")
            continue
        lineas = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
        lineas = [l for l in lineas if not l.startswith(prov["env"] + "=")]
        lineas.append(f'{prov["env"]}="{clave}"')
        env.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        try:
            os.chmod(env, 0o600)
        except OSError:
            pass
        os.environ[prov["env"]] = clave
        load_dotenv(env, override=True)
        print(f"Clave de {prov['nombre']} guardada en .env. Listo.")


def mostrar_tokens():
    """Consumo de la sesión y total guardado, por proveedor. Lee ~/.chronocode/uso.jsonl."""
    print(f"Esta sesión: {TOKENS_SESION['entrada']} tokens de entrada, {TOKENS_SESION['salida']} de salida.")
    if not USO_FILE.exists():
        print("Todavía no hay consumo guardado.")
        return
    totales = {}
    try:
        with open(USO_FILE, encoding="utf-8") as f:
            for linea in f:
                try:
                    d = json.loads(linea)
                except json.JSONDecodeError:
                    continue
                t = totales.setdefault(d.get("proveedor", "?"), [0, 0, 0])
                t[0] += int(d.get("entrada", 0)); t[1] += int(d.get("salida", 0)); t[2] += 1
    except OSError:
        print("No se pudo leer el registro de consumo.")
        return
    if not totales:
        print("Todavía no hay consumo guardado.")
        return
    print("Total guardado, por proveedor:")
    for prov, (ent, sal, n) in sorted(totales.items()):
        print(f"  {prov:<12} {n:>4} peticiones   {ent:>10} entrada   {sal:>8} salida")


def main():
    import sys as _sys
    aplicar_modelos_guardados()
    if len(_sys.argv) >= 3 and _sys.argv[1] == "-p":
        _configuracion_inicial()
        historial = []
        historial.append({"role": "user", "content": " ".join(_sys.argv[2:])})
        try:
            r = responder(historial)
            print(r.get("content", "") if isinstance(r, dict) else r)
        except Exception as e:
            print("ERROR: " + str(e))
        return
    _configuracion_inicial()
    threading.Thread(target=mcp_autoconectar, daemon=True).start()
    nombres = " > ".join(p["nombre"] for p in proveedores_activos()) or "ninguno"
    mostrar_banner(nombres)
    historial = []
    while True:
        try:
            linea = leer_linea()
        except EOFError:
            print()
            break
        except KeyboardInterrupt:
            console.print(Text("Ctrl+C no sale del agente. Escribe /exit para salir.", style="yellow"))
            continue
        if not linea:
            continue
        if linea in ("/exit", "salir"):
            break
        if linea == "/help":
            mostrar_ayuda()
            continue
        if linea == "/clear":
            historial.clear()
            console.clear()
            nombres = " > ".join(p["nombre"] for p in proveedores_activos()) or "ninguno"
            mostrar_banner(nombres)
            continue
        console.print(Rule(style="dim"))
        if linea.startswith("!"):
            cmd = linea[1:].strip()
            if cmd == 'cd' or cmd.startswith('cd '):
                console.print(Text(cambiar_carpeta(cmd[2:].strip()), style='cyan'))
                continue
            if cmd:
                console.print(Text(f"$ {cmd}", style="dim"))
                console.print(Text(_ejecutar_seguro(cmd)))
            continue
        if "@" in linea and not linea.startswith("/"):
            for aviso in activar_menciones(linea):
                console.print(Text(aviso, style="yellow"))
            linea = _sin_menciones(linea)
        if linea.startswith("/"):
            expandida = expandir_comando_personalizado(linea)
            if expandida is not None:
                linea = expandida
        if linea.startswith("/"):
            if not manejar_comando(linea, historial):
                console.print(Text("Comando desconocido. Escribe /help para ver los comandos.",
                                   style="yellow"))
            continue
        if any(tema in linea.lower() for tema in TEMAS_NO_PERMITIDOS):
            console.print(Text("No puedo ayudar con eso: es una actividad ilegal o dañina. "
                               "Si es para aprender ciberseguridad de forma legal, puedo "
                               "explicarte cómo proteger un sistema propio.", style="yellow"))
            continue
        historial.append({"role": "user", "content": linea})
        estado = console.status("ChronoCode pensando...", spinner="dots")
        ESTADO_SPINNER["activo"] = estado
        estado.start()
        respuesta = None
        try:
            respuesta = responder(historial)
        except KeyboardInterrupt:
            console.print(Text("Petición cancelada.", style="yellow"))
        except Exception as e:
            console.print(Text(f"Error inesperado: {type(e).__name__}: {str(e)[:150]}", style="red"))
        finally:
            estado.stop()
            ESTADO_SPINNER["activo"] = None
        if respuesta is None:
            continue
        ULTIMA["texto"] = respuesta
        console.print(Rule(title="ChronoCode", style="green"))
        _md = Markdown(marcar_bloques_sin_lenguaje(respuesta), code_theme="monokai")
        if respuesta.count("\n") > 60:
            with console.pager(styles=True):
                console.print(_md)
        else:
            console.print(_md)
        console.print(Rule(style="dim"))


if __name__ == "__main__":
    main()
