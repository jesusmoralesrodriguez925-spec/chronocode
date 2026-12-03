<div align="center">

<img src="assets/chronocode.png" alt="ChronoCode" width="320">

# ChronoCode 2.0

**Un agente de programación en tu bolsillo.**
Crea, edita y ejecuta código desde Termux en tu Android. Gratis y de código abierto; tú eliges el modelo de IA.

[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-22c55e.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab.svg)](https://www.python.org/)
[![Plataforma](https://img.shields.io/badge/probado-Termux%20(Android)-22c55e.svg)](#instalación)

[Canal de Telegram](https://t.me/chronocode_dv) · [X](https://x.com/chronocodedv) · [Reportar un problema](https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues)

</div>

ChronoCode lee tu proyecto, crea, edita y borra archivos, ejecuta comandos y pruebas, y te pide confirmación antes de cada cambio. Corrige solo cuando una prueba falla, recuerda lo que le pidas y puede usar skills propios. Trae tu propia API Key (BYOK): tus claves y tu código solo se envían al proveedor de IA que elijas.

> **Estado:** probado en Termux (Android) con Gemini y Groq. Los demás proveedores están registrados y se probarán con clave real. Windows, macOS y Linux no están verificados.

## Instalación

**Requisitos:** Python 3, `git` y `less`.

```bash
pkg install -y python git bc less
git clone --depth 1 https://github.com/jesusmoralesrodriguez925-spec/chronocode.git
cd chronocode
pip install -r requirements.txt
python3 chronocode.py
```

La primera vez, ChronoCode te pide una API Key: eliges el proveedor, pegas la clave y se guarda sola en `.env`. No necesitas crear ni editar archivos.

Para abrirlo con un solo comando:

```bash
echo "alias chronocode='python3 $HOME/chronocode/chronocode.py'" >> ~/.bashrc
source ~/.bashrc
chronocode
```

## Proveedores de IA

| Proveedor | Variable en `.env` | Estado |
|---|---|---|
| Gemini | `GEMINI_API_KEY` | Probado con herramientas |
| Groq | `GROQ_API_KEY` | Probado con herramientas |
| Anthropic | `ANTHROPIC_API_KEY` | Conversión de herramientas probada; llamada real pendiente de clave |
| OpenRouter | `OPENROUTER_API_KEY` | Pendiente de prueba con clave |
| OpenAI | `OPENAI_API_KEY` | Pendiente de prueba con clave |
| DeepSeek | `DEEPSEEK_API_KEY` | Pendiente de prueba con clave |
| Mistral AI | `MISTRAL_API_KEY` | Pendiente de prueba con clave |
| Perplexity | `PERPLEXITY_API_KEY` | Pendiente de prueba con clave |
| Grok (xAI) | `XAI_API_KEY` | Pendiente de prueba con clave |
| Hugging Face | `HUGGINGFACE_API_KEY` | Pendiente de prueba con clave |
| Meta AI | `LLAMA_API_KEY` | Pendiente de prueba con clave |

Si un proveedor falla, ChronoCode pasa al siguiente y te dice el motivo en una línea: clave no válida, límite de uso o sin conexión.

## Comandos

Escribe `/` para ver el menú. Al seguir escribiendo, se filtra. Con Enter ejecutas el comando resaltado, o lo completas si necesita un argumento.

| Comando | Qué hace |
|---|---|
| `/help` | Muestra los comandos |
| `/clear` | Borra la conversación y deja solo el banner |
| `/exit` | Sale del agente |
| `/file RUTA` | Carga un archivo en el contexto, con colores |
| `/run CMD` | Ejecuta un comando de terminal (pide confirmación) |
| `/plan TAREA` | Propone un plan sin ejecutar nada; solo si lo apruebas, lo lleva a cabo |
| `/mapa` | Genera el mapa del proyecto (clases y funciones de Python, JS, TS y HTML) |
| `/entorno` | Muestra las versiones de tu sistema y las dependencias del proyecto |
| `/skills` | Lista tus skills; `/skills nuevo NOMBRE` crea uno |
| `/remember TEXTO` | Guarda algo en tu memoria a largo plazo |
| `/memory` | Muestra tu memoria a largo plazo |
| `/key` | Añade o cambia una API Key |
| `/proveedores` | Muestra los proveedores y cuáles tienen clave |
| `/context` | Muestra cuánto espacio usa la conversación |
| `/compact` | Resume la conversación para liberar espacio |
| `/diff` | Muestra los cambios de git con colores |
| `/rewind` | Deshace el último cambio hecho por el agente |

## Comandos de terminal con `!`

Escribe `!` seguido del comando y se ejecuta directamente en tu Termux, sin pasar por el modelo ni pedir confirmación:

```
!ls
!echo hola
!git status
```

La línea se muestra en amarillo como comando de terminal. Los comandos peligrosos (como `rm -rf /`) siguen bloqueados.

**Limitación:** `!cd` no cambia la carpeta del agente, porque cada comando corre en un proceso aparte. Para trabajar en otra carpeta, sal del agente, entra en ella y vuelve a abrirlo.

## Herramientas del agente

| Herramienta | Qué hace | ¿Pide confirmación? |
|---|---|---|
| `Read` | Lee un archivo completo | No |
| `Write` | Crea un archivo nuevo desde cero | Sí, muestra el contenido con colores |
| `Edit` | Cambia solo una parte de un archivo, sin borrar lo demás | Sí, muestra el cambio |
| `Delete` | Borra un archivo o una carpeta dentro de la carpeta de trabajo | Sí, muestra qué va a borrar |
| `Bash` | Ejecuta un comando de Termux | Sí, después de la lista de seguridad |
| `Glob` | Busca archivos por nombre o patrón | No |
| `Grep` | Busca texto dentro de los archivos, con número de línea | No |
| `run_tests` | Revisa la sintaxis, detecta y ejecuta las pruebas del proyecto | Sí, como cualquier comando |
| `TodoWrite` | Lista de pasos para tareas largas, que se marca al avanzar | No |
| `Instalar` | Instala un paquete con `pkg` (solo en Termux) | Sí |
| `Skill` | Carga las instrucciones de un skill cuando la tarea lo pide | No |
| `CrearSkill` | Crea un skill nuevo (solo texto) | Sí |
| `BorrarSkill` | Borra un skill de tu carpeta de skills | Sí |

## Corrección automática

Cuando una prueba o un comando falla, ChronoCode lee el error, corrige el código y vuelve a ejecutar, hasta 3 intentos por petición. Antes de correr las pruebas, muestra los errores de sintaxis que encuentre en el proyecto.

```
ejecuta las pruebas, y si fallan corrige el código hasta que pasen
```

## Mapa del proyecto

Con `/mapa`, ChronoCode guarda las clases y funciones de tus archivos (Python, JavaScript, TypeScript y HTML) en `.chronocode_mapa.json`. Antes de cada petición lo regenera, y el agente lo usa primero para responder sobre tu proyecto sin leer todos los archivos.

## Skills

Un skill es una carpeta con un archivo `SKILL.md` que contiene instrucciones en texto: cómo quieres las pruebas, cómo estructuras una página, tu estilo de commits. Se guardan en `~/.chronocode/skills/`.

```
/skills nuevo mi-estilo
/skills
```

El agente ve solo el nombre y la descripción de cada skill, y carga el cuerpo completo cuando la tarea coincide. Los skills son texto: nunca ejecutan código.

## Memoria a largo plazo

ChronoCode guarda lo que le pidas recordar en `Chrono.md`, en tu carpeta personal, y lo lee al empezar cada conversación.

```
/remember mi lenguaje favorito es Python
/memory
```

## Seguridad

- **Carpeta de trabajo:** el agente solo escribe y borra dentro de la carpeta desde la que lo abriste.
- **Archivos sensibles:** no escribe ni borra `.env`, `.ssh`, `.git`, `.netrc`, `.aws` ni `.gnupg`.
- **Lista de comandos peligrosos:** bloquea comandos destructivos o de sistema, como `rm -rf /`, `mkfs`, `dd` sobre discos, `shutdown`, `sudo` y `curl | sh`.
- **Peticiones no permitidas:** el agente las rechaza antes de llamar al modelo (malware, robo de cuentas o contraseñas, ataques a terceros, fraude).
- **Confirmación:** ningún archivo se escribe ni se borra, y ningún comando del modelo se ejecuta, sin tu `s`.
- **Claves:** `.env` se crea con permisos solo para tu usuario, y las claves no se muestran en pantalla.

Estas capas reducen el riesgo, pero no sustituyen tu criterio: lee cada cambio y cada comando antes de aceptarlo.

## Control de la conversación

- **Esc** o **Ctrl+C** cancelan la respuesta en curso.
- **Dos Esc seguidos** (con el prompt vacío) salen del agente.
- **Ctrl+C** en el prompt no sale: te recuerda usar `/exit`.

## Límites conocidos

- **Límites de uso de los proveedores:** los planes gratuitos tienen límites por minuto o por día. El agente lo indica y pasa al siguiente proveedor.
- **Archivos grandes:** `Read` envía al modelo los primeros 8 000 caracteres.
- **Conexiones lentas:** las peticiones con varias herramientas pueden tardar.
- **Cambio de carpeta:** `!cd` no cambia la carpeta del agente.
- **Mapa:** hoy entiende Python, JavaScript, TypeScript y HTML.

## Próximamente

- Conectores (MCP).
- Integración con `termux-api`.
- Mapa para más lenguajes.

## Versión anterior

La versión 1 ya no está en `main`. Está guardada en el tag `respaldo-v1-completa`:

```bash
git checkout respaldo-v1-completa
```

## Estructura del proyecto

```
chronocode/
├── assets/chronocode.png    # logo
├── chronocode.py            # agente (versión 2.0)
├── install.sh               # crea el comando `chronocode`
├── requirements.txt         # dependencias
├── .env.example             # plantilla de claves, sin valores reales
├── tests/                   # pruebas automáticas
├── .github/workflows/       # comprobación de sintaxis en cada cambio
├── PENDIENTES.md            # trabajos aparte
├── CONTRIBUTING.md
├── LICENSE
├── SECURITY.md
└── README.md
```

## Apoya el proyecto

Si ChronoCode te resulta útil, puedes contribuir con una donación en USDT:

- **Red:** BNB Smart Chain (BEP20)
- **Dirección:** `0xe10D30B2914B49d28C8a4BE47e10D9FF61dbeE83`

Envía únicamente USDT por la red BEP20. Otras redes pueden provocar la pérdida de los fondos.

## Licencia

Distribuido bajo licencia MIT. Las contribuciones son bienvenidas: abre un issue o un pull request.
