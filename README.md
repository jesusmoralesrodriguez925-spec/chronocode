<div align="center">

<img src="assets/chronocode.png" alt="ChronoCode" width="300">

# ChronoCode 2.0

### Un agente de programación con IA en tu bolsillo

Crea, edita y ejecuta código desde Termux en tu Android.
Gratis, de código abierto y con tu propia API Key.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-22c55e?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Termux](https://img.shields.io/badge/probado%20en-Termux-22c55e?style=flat-square)](#instalación)
[![Estrellas](https://img.shields.io/github/stars/jesusmoralesrodriguez925-spec/chronocode?style=flat-square&color=f59e0b)](https://github.com/jesusmoralesrodriguez925-spec/chronocode/stargazers)
[![Forks](https://img.shields.io/github/forks/jesusmoralesrodriguez925-spec/chronocode?style=flat-square&color=0ea5e9)](https://github.com/jesusmoralesrodriguez925-spec/chronocode/network/members)

[![Telegram](https://img.shields.io/badge/Telegram-@chronocode__dv-26A5E4?style=flat-square&logo=telegram&logoColor=white)](https://t.me/chronocode_dv)
[![X](https://img.shields.io/badge/X-@chronocodedv-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/chronocodedv)
[![Web](https://img.shields.io/badge/web-GitHub%20Pages-22c55e?style=flat-square)](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/)

**[Instalación](#instalación)** · **[Comandos](#comandos)** · **[Seguridad](#seguridad)** · **[Donar](#donaciones)** · **[Reportar un problema](https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues)**

</div>

---

## ¿Qué es ChronoCode?

ChronoCode es un agente de programación que trabaja en tu terminal. Lee tu proyecto, crea y edita archivos, ejecuta comandos y pruebas, y **te pide confirmación antes de cada cambio**. Si una prueba falla, corrige el código y vuelve a probar.

Trae tu propia API Key (BYOK): tus claves y tu código solo se envían al proveedor de IA que elijas. No hay servidores propios ni cuentas.

> **Estado:** probado en Termux (Android) con Gemini y Groq. Otros proveedores están registrados y se probarán con clave real. Windows, macOS y Linux no están verificados.

## Lo nuevo en la versión 2.0

| | Función | Qué hace |
|:---:|---|---|
| 🔁 | **Autocorrección** | Si una prueba o un comando falla, lee el error, corrige y reintenta (hasta 3 veces). |
| 🗺️ | **Mapa del proyecto** | `/mapa` guarda las clases y funciones de tu proyecto para responder sin leer todo. |
| 🧩 | **Skills propios** | Enseña tu forma de trabajar con archivos de texto que el agente carga cuando hace falta. |
| 🌐 | **Servidor local** | `/servir` muestra tu página en el navegador del teléfono, solo en `localhost`. |
| 📋 | **Lista de pasos** | Para tareas largas, el agente se hace una lista y la marca al avanzar. |
| 🔍 | **Revisión previa** | Antes de las pruebas, detecta errores de sintaxis y te los muestra. |
| 🧠 | **Memoria** | `/remember` guarda lo que le pidas recordar en tu carpeta personal. |
| 🖥️ | **Comandos con `!`** | `!ls` ejecuta directamente en Termux, sin pasar por el modelo. |

## Instalación

**Requisitos:** Python 3, `git`, `bc` y `less`.

```bash
pkg install -y python git bc less
git clone --depth 1 https://github.com/jesusmoralesrodriguez925-spec/chronocode.git
cd chronocode
pip install -r requirements.txt
python3 chronocode.py
```

La primera vez, ChronoCode te pide tu API Key: eliges el proveedor, pegas la clave y se guarda sola en `.env`. No necesitas editar archivos.

Para abrirlo con un solo comando:

```bash
echo "alias chronocode='python3 $HOME/chronocode/chronocode.py'" >> ~/.bashrc
source ~/.bashrc
chronocode
```

## Proveedores de IA

| Proveedor | Variable en `.env` | Estado |
|---|---|---|
| Gemini | `GEMINI_API_KEY` | ✅ Probado con herramientas |
| Groq | `GROQ_API_KEY` | ✅ Probado con herramientas |
| Anthropic | `ANTHROPIC_API_KEY` | 🟡 Conversión probada; llamada real pendiente de clave |
| OpenRouter | `OPENROUTER_API_KEY` | ⚪ Pendiente de prueba con clave |
| OpenAI | `OPENAI_API_KEY` | ⚪ Pendiente de prueba con clave |
| DeepSeek | `DEEPSEEK_API_KEY` | ⚪ Pendiente de prueba con clave |
| Mistral AI | `MISTRAL_API_KEY` | ⚪ Pendiente de prueba con clave |
| Perplexity | `PERPLEXITY_API_KEY` | ⚪ Pendiente de prueba con clave |
| Grok (xAI) | `XAI_API_KEY` | ⚪ Pendiente de prueba con clave |
| Hugging Face | `HUGGINGFACE_API_KEY` | ⚪ Pendiente de prueba con clave |
| Meta AI | `LLAMA_API_KEY` | ⚪ Pendiente de prueba con clave |

Si un proveedor falla, ChronoCode pasa al siguiente y te dice el motivo en una línea: clave no válida, límite de uso o sin conexión.

## Comandos

Escribe `/` para ver el menú. Al seguir escribiendo, se filtra. Con Enter ejecutas el comando resaltado.

| Comando | Qué hace |
|---|---|
| `/plan TAREA` | Propone un plan sin ejecutar nada; lo lleva a cabo solo si lo apruebas |
| `/mapa` | Genera el mapa del proyecto (Python, JavaScript, TypeScript y HTML) |
| `/entorno` | Muestra las versiones de tu sistema y las dependencias del proyecto |
| `/skills` | Lista tus skills; `/skills nuevo NOMBRE` crea uno |
| `/servir` | Muestra la carpeta del proyecto en `localhost` para verla en el navegador |
| `/parar` | Detiene el servidor local |
| `/file RUTA` | Carga un archivo en el contexto, con colores |
| `/run CMD` | Ejecuta un comando de terminal (pide confirmación) |
| `/remember TEXTO` | Guarda algo en tu memoria a largo plazo |
| `/memory` | Muestra tu memoria |
| `/key` | Añade o cambia una API Key |
| `/proveedores` | Muestra los proveedores y cuáles tienen clave |
| `/context` | Muestra cuánto espacio usa la conversación |
| `/compact` | Resume la conversación para liberar espacio |
| `/diff` | Muestra los cambios de git con colores |
| `/rewind` | Deshace el último cambio hecho por el agente |
| `/clear` · `/help` · `/exit` | Borra el chat, muestra ayuda o sale |

Cualquier otro texto se envía al agente. Por ejemplo: `crea una página index.html con un botón y muéstrame cómo se ve`.

## Herramientas del agente

| Herramienta | Qué hace | ¿Pide confirmación? |
|---|---|:---:|
| `Read` | Lee un archivo completo | No |
| `Write` | Crea un archivo nuevo | Sí |
| `Edit` | Cambia solo una parte de un archivo | Sí |
| `Delete` | Borra un archivo o carpeta dentro del proyecto | Sí |
| `Bash` | Ejecuta un comando de Termux | Sí |
| `Glob` · `Grep` | Busca archivos y texto dentro de ellos | No |
| `run_tests` | Revisa la sintaxis y ejecuta las pruebas del proyecto | Sí |
| `TodoWrite` | Lista de pasos que se marca al avanzar | No |
| `Instalar` | Instala un paquete con `pkg` (solo en Termux) | Sí |
| `Skill` · `CrearSkill` · `BorrarSkill` | Carga, crea o borra skills | Solo crear y borrar |
| `Servir` | Abre el servidor local del proyecto | Sí |

## Skills

Un skill es una carpeta con un `SKILL.md`: instrucciones en texto que el agente carga cuando la tarea lo necesita. Se guardan en `~/.chronocode/skills/`. Los skills **nunca ejecutan código**.

```
/skills nuevo mi-estilo
```

## Servidor local

`/servir` sirve tu proyecto solo en `localhost`, para verlo en el navegador de tu teléfono. Bloquea archivos ocultos como `.env` o `.git`, y `/parar` lo detiene.

## Seguridad

- **Carpeta de trabajo:** el agente solo escribe, borra y sirve archivos dentro de la carpeta desde la que lo abriste.
- **Archivos sensibles:** nunca toca `.env`, `.ssh`, `.git`, `.netrc`, `.aws` ni `.gnupg`.
- **Comandos peligrosos:** bloqueados por una lista (`rm -rf /`, `mkfs`, `sudo`, `curl | sh`, entre otros).
- **Confirmación:** ningún archivo cambia y ningún comando del modelo se ejecuta sin tu `s`.
- **Claves:** `.env` se crea con permisos solo para tu usuario, y las claves no se muestran en pantalla.

Estas capas reducen el riesgo, pero no sustituyen tu criterio: revisa cada cambio antes de aceptarlo.

## Límites conocidos

- Los planes gratuitos de los proveedores tienen límites por minuto o por día.
- `Read` envía al modelo los primeros 8 000 caracteres de un archivo.
- El mapa entiende Python, JavaScript, TypeScript y HTML.
- `!cd` no cambia la carpeta del agente: sal, entra en la carpeta y vuelve a abrirlo.

## Próximamente

- Conectores MCP.
- Integración con `termux-api`.
- Mapa para más lenguajes.

## Donaciones

ChronoCode es gratis y seguirá siéndolo. Si te ayuda a programar, puedes apoyar su desarrollo con una donación voluntaria en USDT:

- **Red:** BNB Smart Chain (BEP20)
- **Dirección:** `0xe10D30B2914B49d28C8a4BE47e10D9FF61dbeE83`

⚠️ Envía **solo USDT por la red BEP20**. Otras redes pueden provocar la pérdida de los fondos. Esta es la dirección pública de donación; nunca te pediremos claves privadas ni frases de recuperación.

## Enlaces importantes

| Enlace | Dónde |
|---|---|
| Repositorio | [github.com/jesusmoralesrodriguez925-spec/chronocode](https://github.com/jesusmoralesrodriguez925-spec/chronocode) |
| Web | [jesusmoralesrodriguez925-spec.github.io/chronocode-web](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/) |
| Canal de Telegram | [t.me/chronocode_dv](https://t.me/chronocode_dv) |
| X | [x.com/chronocodedv](https://x.com/chronocodedv) |
| Reportar un problema | [Issues](https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues) |
| Política del consumidor | [Ver](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/legal/politica-consumidor.html) |
| Política de privacidad | [Ver](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/legal/politica-privacidad.html) |
| Términos de uso | [Ver](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/legal/terminos-uso.html) |

## Versión anterior

La versión 1 está guardada en el tag `respaldo-v1-completa`:

```bash
git checkout respaldo-v1-completa
```

## Licencia

Distribuido bajo licencia [MIT](LICENSE). Las contribuciones son bienvenidas: abre un issue o un pull request.

<div align="center">

Hecho para programar desde cualquier lugar.

</div>
