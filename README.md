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

[![Telegram](https://img.shields.io/badge/Telegram-@chronocode__dv-26A5E4?style=flat-square&logo=telegram&logoColor=white)](https://t.me/chronocode_dv)
[![X](https://img.shields.io/badge/X-@chronocodedv-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/chronocodedv)
[![Web](https://img.shields.io/badge/web-GitHub%20Pages-22c55e?style=flat-square)](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/)

**[Instalación](#instalación)** · **[Comandos](#comandos)** · **[Servicios (MCP)](#servicios-mcp)** · **[Seguridad](#seguridad)** · **[Donar](#donaciones)**

</div>

---

## ¿Qué es ChronoCode?

ChronoCode es un agente de programación que trabaja en tu terminal. Lee tu proyecto, crea y edita archivos, ejecuta comandos y pruebas, y **te pide confirmación antes de cada cambio**. Si una prueba falla, corrige el código y vuelve a probar.

Trae tu propia API Key (BYOK): tus claves y tu código solo se envían al proveedor de IA que elijas. No hay servidores propios ni cuentas.

> **Plataforma:** ChronoCode es un agente de bolsillo para **Termux en Android**. Probado con Gemini y Groq; los demás proveedores de IA están soportados.

## Lo nuevo en la versión 2.0

| | Función | Qué hace |
|:---:|---|---|
| 🔁 | **Autocorrección** | Si una prueba o un comando falla, lee el error, corrige y reintenta (hasta 3 veces). |
| ✅ | **Verificación de sintaxis** | Tras cada archivo guardado, muestra ✓ o ✗ en pantalla y corrige si hace falta. |
| 🗺️ | **Mapa del proyecto** | `/mapa` guarda clases y funciones (Python, JS, TS, HTML y otros lenguajes) y se actualiza al cambiar archivos. |
| 🧩 | **Skills propios** | Instrucciones en texto que el agente carga cuando hace falta. Nunca ejecutan código. |
| 🌐 | **Servidor local** | `/servir` muestra tu página en el navegador del teléfono, solo en `localhost`. |
| 🔌 | **Servicios MCP** | Conecta servicios externos con un comando (ver abajo). |
| 🔑 | **Claves** | `/key` añade y borra claves por nombre, guardadas en tu `.env` local. |
| 🧠 | **Memoria** | `/remember` guarda lo que le pidas recordar en tu carpeta personal. |
| 🖥️ | **Comandos con `!`** | `!ls` ejecuta directo en Termux. `!cd` cambia la carpeta de trabajo. |

## Instalación

**Requisitos:** Python 3, `git`, `bc`, `less` y `nodejs-lts` (para servicios MCP locales).

```bash
pkg install -y python git bc less nodejs-lts
git clone --depth 1 https://github.com/jesusmoralesrodriguez925-spec/chronocode.git
cd chronocode
pip install -r requirements.txt
python3 chronocode.py
```

La primera vez, ChronoCode te pide tu API Key y la guarda sola en `.env`.

Para abrirlo con un solo comando:

```bash
echo "alias chronocode='python3 $HOME/chronocode/chronocode.py'" >> ~/.bashrc
source ~/.bashrc
chronocode
```

## Comandos

Escribe `/` para ver el menú. Con Enter ejecutas el comando resaltado.

| Comando | Qué hace |
|---|---|
| `/plan TAREA` | Propone un plan sin ejecutar nada; lo lleva a cabo solo si lo apruebas |
| `/mapa` | Genera el mapa del proyecto |
| `/entorno` | Muestra versiones de tu sistema y dependencias del proyecto |
| `/skills` | Lista tus skills; `/skills nuevo NOMBRE` crea uno |
| `/servir` · `/parar` | Muestra o detiene tu proyecto en `localhost` |
| `/mcp` | Gestiona servicios MCP (ver siguiente sección) |
| `/key` | Añade o borra una clave: `/key add NOMBRE CLAVE` · `/key del NOMBRE` |
| `/proveedores` | Muestra los proveedores de IA y cuáles tienen clave |
| `/file RUTA` · `/run CMD` | Carga un archivo o ejecuta un comando (con confirmación) |
| `/remember TEXTO` · `/memory` | Guarda y muestra tu memoria |
| `/context` · `/compact` | Muestra y reduce el espacio que usa la conversación |
| `/diff` · `/rewind` | Muestra los cambios de git o deshace el último cambio del agente |
| `/clear` · `/help` · `/exit` | Borra el chat, muestra ayuda o sale |

Cualquier otro texto se envía al agente.

## Servicios (MCP)

Un servicio MCP le da al agente acceso a herramientas externas. Se conecta con un comando, sin tocar archivos.

**Para servicios que ofrecen una dirección web** (la mayoría):

```
/mcp add NOMBRE https://la-direccion-del-servicio
/mcp iniciar NOMBRE
```

Después, menciónalo con `@` para usarlo en esa petición:

```
@NOMBRE ¿qué hay en mi cuenta?
```

Hay tres formas de autorizar, según el servicio:

| Tipo | Qué hace el usuario | Ejemplo probado |
|---|---|---|
| **Sin cuenta** | Nada: solo `/mcp add` e `/mcp iniciar` | Microsoft Learn (`https://learn.microsoft.com/api/mcp`) |
| **Código de dispositivo** | `/mcp login NOMBRE`, abre el enlace y aprueba | GitHub |
| **Token** | `/mcp token NOMBRE` y pega su token (no se muestra) | GitHub con token |

**Quitar un servicio:** `/mcp quitar NOMBRE`, o `/mcp quitar todos`.

**Lectura y escritura:** el modelo solo ve las herramientas de **lectura** de cada servicio, que no piden confirmación. Las de escritura no se le ofrecen todavía.

**Dónde se guardan:** en `~/.chronocode/mcp.json`, con permisos solo para tu usuario. Los tokens nunca se muestran en pantalla.

**Limitaciones conocidas:**
- Los servicios que exigen inicio de sesión con navegador (como Notion o Gmail) quedan fuera del alcance.
- Los tokens caducan según el servicio. Para renovarlos, vuelve a usar `/mcp login` o `/mcp token`.

## Herramientas del agente

| Herramienta | Qué hace | ¿Pide confirmación? |
|---|---|:---:|
| `Read` · `Glob` · `Grep` | Lee archivos y busca por nombre o texto | No |
| `Write` · `Edit` | Crea o cambia archivos (con verificación de sintaxis) | Sí |
| `Delete` | Borra un archivo o carpeta dentro del proyecto | Sí |
| `Bash` | Ejecuta un comando de Termux | Sí |
| `run_tests` | Revisa la sintaxis y ejecuta las pruebas del proyecto | Sí |
| `TodoWrite` | Lista de pasos que se marca al avanzar | No |
| `Instalar` | Instala un paquete con `pkg` (solo en Termux) | Sí |
| `Skill` · `CrearSkill` · `BorrarSkill` | Carga, crea o borra skills | Solo crear y borrar |
| `Servir` | Abre el servidor local del proyecto | Sí |
| Herramientas MCP de lectura | Lo que ofrezca cada servicio conectado | No |

## Seguridad

- **Carpeta de trabajo:** el agente solo escribe, borra y sirve archivos dentro de la carpeta desde la que lo abriste.
- **Archivos sensibles:** nunca toca `.env`, `.ssh`, `.git`, `.netrc`, `.aws` ni `.gnupg`.
- **Comandos peligrosos:** bloqueados por una lista (`rm -rf /`, `mkfs`, `sudo`, `curl | sh`, entre otros).
- **Interactivos:** comandos como `python` sin archivo se bloquean para que no se queden esperando.
- **Confirmación:** ningún archivo cambia y ningún comando del modelo se ejecuta sin tu `s`.
- **Claves y tokens:** se guardan en archivos protegidos y nunca se muestran en pantalla.

Estas capas reducen el riesgo, pero no sustituyen tu criterio: revisa cada cambio antes de aceptarlo.

## Alcance

**Soportado:** Termux en Android. Proveedores de IA: Gemini y Groq (probados); OpenRouter, OpenAI, DeepSeek, Mistral AI, Perplexity, Grok (xAI), Hugging Face, Meta AI y Anthropic (soportados).

**Fuera del alcance:** Windows, macOS y Linux, y los servicios que exigen inicio de sesión con navegador (como Notion o Gmail).

**Opcional:** pruebas automáticas para MCP y revisión de las políticas legales.

## Donaciones

ChronoCode es gratis y seguirá siéndolo. Si te ayuda, puedes apoyar su desarrollo con una donación voluntaria en USDT:

- **Red:** BNB Smart Chain (BEP20)
- **Dirección:** `0xe10D30B2914B49d28C8a4BE47e10D9FF61dbeE83`

⚠️ Envía **solo USDT por la red BEP20**. Otras redes pueden provocar la pérdida de los fondos. Nunca te pediremos claves privadas ni frases de recuperación.

## Enlaces importantes

| Enlace | Dónde |
|---|---|
| Repositorio | [github.com/jesusmoralesrodriguez925-spec/chronocode](https://github.com/jesusmoralesrodriguez925-spec/chronocode) |
| Web | [jesusmoralesrodriguez925-spec.github.io/chronocode-web](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/) |
| Telegram | [t.me/chronocode_dv](https://t.me/chronocode_dv) |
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
