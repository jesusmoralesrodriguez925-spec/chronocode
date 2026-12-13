<div align="center">

<img src="assets/chronocode.png" alt="ChronoCode" width="260">

# ChronoCode

**Un agente de programación con IA que funciona en tu teléfono.**

Crea, edita y ejecuta código desde Termux en Android. Gratis, de código abierto y con tu propia API Key.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-22c55e?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Termux](https://img.shields.io/badge/Termux-Android-22c55e?style=flat-square&logo=android&logoColor=white)](#instalación)
[![GitHub](https://img.shields.io/badge/GitHub-repositorio-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/jesusmoralesrodriguez925-spec/chronocode)

[![Web](https://img.shields.io/badge/web-landing-22c55e?style=flat-square)](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/)
[![Telegram](https://img.shields.io/badge/Telegram-@chronocode__dv-26A5E4?style=flat-square&logo=telegram&logoColor=white)](https://t.me/chronocode_dv)
[![X](https://img.shields.io/badge/X-@chronocodedv-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/chronocodedv)
[![Reportar](https://img.shields.io/badge/reportar%20un%20problema-issues-f59e0b?style=flat-square)](https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues)

</div>

---

## Qué es

ChronoCode lee tu proyecto, crea y edita archivos, ejecuta comandos y pruebas, y **te pide confirmación antes de cada cambio**. Si una prueba falla, intenta corregir el código y vuelve a probar.

- **Pensado para el móvil:** funciona en Termux, sin necesidad de una computadora.
- **Tu clave, tu control (BYOK):** tus claves y tu código solo se envían al proveedor de IA que elijas.
- **Sin cuentas ni servidores propios:** no hay registro ni base de datos de usuarios.
- **Extensible con MCP:** conecta servicios externos con un comando.

> **Importante:** ChronoCode usa modelos de IA, y como cualquier agente de programación **puede cometer errores**: escribir código incorrecto, interpretar mal una petición o proponer cambios que no querías. Revisa cada cambio antes de aceptarlo, y mantén copias de seguridad de tu trabajo (por ejemplo, con `git`).

## Instalación

Requisitos: Termux, Python 3, `git`, `bc`, `less` y `nodejs-lts` (solo si usarás servicios MCP locales).

## Instalación rápida (Termux): dos comandos.

```
git clone --depth 1 https://github.com/jesusmoralesrodriguez925-spec/chronocode.git
cd chronocode
bash install.sh
```

`install.sh` instala lo que falte (pide tu confirmación antes de usar `pkg`), descarga las dependencias y crea el comando `chronocode`. Luego escribe `chronocode` y listo.

`install.sh`reintenta la descarga si la red falla. La primera vez, `ChronoCode` pide tu API Key y la guarda en un archivo .env local.

## Uso básico

Escribe lo que necesitas en lenguaje natural:

```
- crea una página index.html con un botón que diga Pulsame
- ejecuta las pruebas y, si fallan, corrige el código
- explícame qué hace el archivo main.py
```

Escribe `/` para ver los comandos. Los principales:

| Comando | Qué hace |
|---|---|
| `/plan TAREA` | Propone un plan sin ejecutar nada |
| `/mapa` | Mapa de clases y funciones del proyecto |
| `/entorno` | Versiones de tu sistema y dependencias |
| `/skills` | Lista tus skills; `/skills nuevo NOMBRE` crea uno |
| `/servir` · `/parar` | Muestra tu proyecto en el navegador del teléfono (`localhost`) |
| `/mcp` | Gestiona servicios MCP |
| `/key add NOMBRE CLAVE` · `/key del NOMBRE` | Añade o borra una clave de proveedor |
| `/proveedores` | Proveedores de IA y cuáles tienen clave |
| `/remember TEXTO` · `/memory` | Guarda y muestra tu memoria |
| `/diff` · `/rewind [N]` | Cambios de git, o deshacer las últimas N acciones del agente |
| `/help` · `/exit` | Ayuda o salir |

Los comandos que empiezan con `!` se ejecutan directamente en Termux, sin pasar por el modelo: `!ls`, `!git status`.

## Verificación

- **Por archivo:** cada `.py` que se escribe o edita se revisa de inmediato (✓ o ✗ en pantalla).
- **Al terminar la petición:** se revisan de nuevo los `.py` que cambiaron, antes de la respuesta final.

## Herramientas del agente

| Herramienta | Qué hace | Confirmación |
|---|---|:---:|
| Lectura y búsqueda (`Read`, `Glob`, `Grep`) | Lee archivos y busca por nombre o contenido | No |
| Escritura y edición (`Write`, `Edit`) | Crea o cambia archivos, con verificación de sintaxis | Sí |
| Borrado (`Delete`) | Borra archivos o carpetas dentro del proyecto | Sí |
| Comandos (`Bash`) | Ejecuta comandos de Termux | Sí |
| Pruebas (`run_tests`) | Revisa la sintaxis y ejecuta las pruebas del proyecto | Sí |
| Planificación (`TodoWrite`) | Lista de pasos que se marca al avanzar | No |
| Paquetes (`Instalar`) | Instala paquetes con `pkg` | Sí |
| Skills (`Skill`, `CrearSkill`, `BorrarSkill`) | Carga, crea o borra instrucciones propias | Sí, al crear o borrar |
| Servidor local (`Servir`) | Muestra el proyecto en `localhost` | Sí |

## Servicios MCP

ChronoCode puede usar herramientas de cualquier servicio MCP que acepte conexión local (stdio) o remota (HTTP/SSE). Se añade con `/mcp add`, se inicia con `/mcp iniciar` y se menciona con `@NOMBRE` en tu petición.

Según el servicio, la autorización puede ser sin cuenta, con código de dispositivo o con token. El único tipo que todavía no está soportado es el inicio de sesión con redirección por navegador.

El agente solo ofrece al modelo las herramientas de **lectura** de cada servicio. Para quitar un servicio: `/mcp quitar NOMBRE`, o `/mcp quitar todos`.

## ChronoCode como servidor MCP

ChronoCode también se puede conectar a otras aplicaciones como servidor MCP. Así, herramientas como Cursor, Windsurf, Claude Desktop u otros agentes pueden usar sus herramientas. El código está en [`servidor-mcp/`](servidor-mcp/).

**Herramientas que expone:** `leer_archivo`, `listar_directorio`, `buscar_texto`, `proponer_escritura`, `aplicar_escritura`, `proponer_comando`, `ejecutar_comando` y `estado_proyecto`.

**Dos modos:**
- **Seguro** (por defecto): las escrituras y los comandos se simulan; no se ejecuta nada real. Es el modo de la versión en la nube.
- **Local** (`CHRONO_MODO=local`, en tu computadora): las escrituras y los comandos se proponen primero y solo se aplican con una segunda llamada explícita.

**Conexión local (stdio)**, en la configuración del cliente:

```json
{
  "mcpServers": {
    "chronocode": {
      "command": "python3",
      "args": ["/ruta/a/servidor-mcp/mcp_server.py"]
    }
  }
}
```

**Conexión remota (SSE):** si el servidor está desplegado, la dirección es `https://TU-SERVICIO/sse`. La pantalla exacta para añadirlo cambia según el cliente; consulta su documentación MCP.

## Proveedores de IA

ChronoCode funciona con tu propia clave. Cada clave se añade con `/key add NOMBRE CLAVE`, y la lista de modelos se consulta con `/modelo lista NOMBRE`.

| Proveedor | Variable de clave | Lista de modelos | Probado con clave real |
|---|---|---|---|
| Gemini | `GEMINI_API_KEY` | Documentación oficial | Sí |
| Groq | `GROQ_API_KEY` | Documentación oficial | Sí |
| OpenAI | `OPENAI_API_KEY` | Documentación oficial | Sí |
| Meta AI | `LLAMA_API_KEY` | Por confirmar en la documentación oficial | Sí |
| Anthropic | `ANTHROPIC_API_KEY` | Documentación oficial | Pendiente |
| OpenRouter | `OPENROUTER_API_KEY` | Documentación oficial | Pendiente |
| Mistral AI | `MISTRAL_API_KEY` | Documentación oficial | Pendiente |
| Perplexity | `PERPLEXITY_API_KEY` | Documentación oficial | Pendiente |
| Grok (xAI) | `XAI_API_KEY` | Documentación oficial | Pendiente |
| DeepSeek | `DEEPSEEK_API_KEY` | Documentación oficial | Pendiente |
| Hugging Face | `HUGGINGFACE_API_KEY` | Documentación oficial | Pendiente |

Si un proveedor falla, ChronoCode pasa al siguiente y te dice el motivo: clave no válida, límite de uso o falta de conexión.

## Elegir el modelo

Con `/modelo lista PROVEEDOR` ves los modelos disponibles para tu clave. La lista se consulta en el endpoint oficial de cada proveedor, salvo Meta AI, que está pendiente de confirmar en su documentación oficial.

Un modelo más grande suele dar mejores resultados, pero gasta más cuota. En OpenAI, Groq y Hugging Face la lista incluye modelos que no sirven para chat, así que elige uno de texto.

## Seguridad

- **Aviso ante claves:** si tu mensaje contiene una clave con formato conocido (Gemini, Groq, OpenAI, GitHub), ChronoCode pregunta antes de enviarlo al modelo.
- **Registro de acciones:** cada cambio del agente queda anotado con fecha en `~/.chronocode/acciones.log`.
- **Confirmación agrupada (opcional):** con `CHRONO_CONFIRMAR_AGRUPADA=1`, los cambios de una petición se muestran juntos y se aplican con una sola confirmación. Por defecto, cada archivo se confirma por separado.
- **Reintentos:** si el proveedor no responde por red o da error de servidor, ChronoCode reintenta antes de pasar al siguiente proveedor.

- **Carpeta de trabajo:** el agente solo escribe, borra y sirve archivos dentro de la carpeta desde la que lo abriste.
- **Archivos sensibles:** nunca toca `.env`, `.ssh`, `.git`, `.netrc`, `.aws` ni `.gnupg`.
- **Comandos peligrosos:** una lista bloquea comandos destructivos (`rm -rf /`, `mkfs`, `sudo`, `curl | sh`, entre otros).
- **Comandos interactivos:** se bloquean para que no se queden esperando (por ejemplo, `python` sin archivo).
- **Confirmación:** ningún cambio en archivos ni ningún comando propuesto por el modelo se ejecuta sin tu aprobación.
- **Claves y tokens:** se guardan en archivos protegidos y nunca se muestran en pantalla.

Estas protecciones reducen el riesgo, pero no reemplazan tu criterio: revisa cada cambio antes de aceptarlo.

## Alcance

- **Plataforma:** Termux en Android. ChronoCode está diseñado para el teléfono.
- **Fuera del alcance:** Windows, macOS y Linux de escritorio, y los servicios MCP que exigen inicio de sesión con navegador.

## Veracidad de las respuestas

El modelo puede equivocarse al redactar. Por eso ChronoCode compara sus afirmaciones con lo que devolvieron las herramientas:

- Si dice que creó, cambió o ejecutó algo que no se confirmó, añade un aviso.
- Si dice que algo no existe pero la herramienta sí lo leyó, añade un aviso.
- Las acciones canceladas o fallidas se reportan tal cual.

## Limitaciones conocidas

- Los planes gratuitos de los proveedores de IA tienen límites por minuto o por día.
- Al leer archivos grandes, el agente envía al modelo solo una parte del contenido.
- El mapa del proyecto detecta con precisión Python; para otros lenguajes, la detección es aproximada.
- `!cd` no cambia la carpeta del agente: sal de ChronoCode, entra en la carpeta y vuelve a abrirlo.

## Contribuir

Las contribuciones son bienvenidas. Lee [CONTRIBUTING.md](CONTRIBUTING.md) y abre un issue o un pull request. Para reportar vulnerabilidades, sigue [SECURITY.md](SECURITY.md).

## Donaciones

ChronoCode es gratuito y seguirá siéndolo. Si te resulta útil, puedes apoyar su desarrollo con una donación voluntaria en USDT:

- **Red:** BNB Smart Chain (BEP20)
- **Dirección:** `0xe10D30B2914B49d28C8a4BE47e10D9FF61dbeE83`

Envía únicamente USDT por la red BEP20. Otras redes pueden provocar la pérdida de los fondos.

## Enlaces

| Recurso | Enlace |
|---|---|
| Sitio web | [jesusmoralesrodriguez925-spec.github.io/chronocode-web](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/) |
| Telegram | [t.me/chronocode_dv](https://t.me/chronocode_dv) |
| X | [x.com/chronocodedv](https://x.com/chronocodedv) |
| Política del consumidor | [Ver](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/legal/politica-consumidor.html) |
| Política de privacidad | [Ver](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/legal/politica-privacidad.html) |
| Términos de uso | [Ver](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/legal/terminos-uso.html) |

## Versiones

**Versión actual: 2.0.0** (con mejoras de seguridad, reintentos, verificación final y confirmación agrupada opcional)

| Versión | Estado | Resumen |
|---|---|---|
| 1.0.0 | Anterior | Primera versión del agente para Termux, con API Key propia (BYOK). Tag `v1.0.0`. |
| 2.0.0 | Actual | Verificación de sintaxis, corrección automática, mapa del proyecto, skills, servicios MCP y gestión de claves con `/key`. Tag `v2.0.0`. |

Notas completas de cada versión en [Releases](https://github.com/jesusmoralesrodriguez925-spec/chronocode/releases).

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
