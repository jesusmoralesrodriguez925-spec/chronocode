<div align="center">

<img src="assets/chronocode.png" alt="ChronoCode" width="260">

# ChronoCode

**El copiloto de IA para tu bolsillo.**
No reemplaza a tu PC, pero te ayuda cuando no la tienes a mano.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-22c55e?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Termux](https://img.shields.io/badge/Termux-Android-22c55e?style=flat-square&logo=android&logoColor=white)](#instalación)

[Web](https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/) · [Telegram](https://t.me/chronocode_dv) · [X](https://x.com/chronocodedv) · [Reportar un problema](https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues)

</div>

---

## Qué es

ChronoCode es un agente de programación para Termux, en Android. Lo usas escribiendo lo que necesitas en lenguaje natural, como si le hablaras a un compañero: "arregla este error", "revisa este log", "crea un bot pequeño".

Funciona con tu propia API Key. Tus claves y tu código solo se envían al proveedor de IA que elijas. No hay cuentas ni servidores propios.

## Para qué sirve, y para qué no

ChronoCode está pensado para **tareas tácticas en el móvil**: cosas pequeñas y rápidas que necesitas resolver sin tener la PC a mano.

| ChronoCode (Termux) | Agente de escritorio |
|---|---|
| Arreglar un script o un error puntual | Refactorizar un repositorio grande |
| Revisar un log mientras estás fuera | Diseñar una arquitectura compleja |
| Crear un bot o una página pequeña | Trabajar en varios proyectos a la vez |
| Preparar un texto o una idea en el transporte | Sesiones largas con mucho contexto |

Para proyectos grandes, una PC con un agente de escritorio sigue siendo la mejor opción.

## Casos de uso

- **Arreglar un bug desde el móvil.** Pega el error y pide la corrección. ChronoCode propone el cambio, tú lo confirmas con `s`, y puede ejecutar las pruebas para comprobarlo.
- **Revisar un log.** Usa `!tail -50 registro.log` y pide un resumen de lo que falló.
- **Crear un bot de Telegram pequeño.** Describe lo que necesitas, revisa el archivo que se crea y ejecútalo con `!python3 bot.py`.
- **Recordar algo entre sesiones.** Con `/remember` guardas lo importante, y ChronoCode lo tiene en cuenta la próxima vez.

## Cómo funciona

Cuando escribes una petición, ChronoCode sigue estos pasos:

1. **Envía tu petición al modelo** que elegiste, junto con la memoria y, si existe, el mapa del proyecto.
2. **El modelo decide qué necesita:** leer un archivo, buscar texto, crear o editar un archivo, o ejecutar un comando.
3. **Las acciones que cambian algo te piden confirmación.** Verás qué va a hacer, con el contenido o el cambio exacto, y solo se aplica con tu `s`. Puedes decir `N` y no pasa nada.
4. **Verifica lo que escribe.** Cada archivo Python que cambia se revisa de inmediato (✓ o ✗). Al terminar la petición, se revisan de nuevo los archivos que cambiaron.
5. **Corrige si algo falla.** Si una prueba o un comando falla, intenta corregir y volver a probar, hasta 3 veces, siempre con tu confirmación.
6. **Revisa su propia respuesta.** Si el texto dice que hizo un cambio que ninguna herramienta confirmó, ChronoCode lo avisa al final.
7. **Deja registro y se puede deshacer.** Cada acción queda anotada con fecha en `~/.chronocode/acciones.log`. Con `/rewind` deshaces la última acción, y con `/rewind N` las últimas N de la sesión.

Si un proveedor de IA no responde, ChronoCode pasa al siguiente que tengas configurado y te dice por qué falló el anterior.

## Instalación

Requisitos: Termux y conexión a internet.

```
pkg install -y python git
git clone --depth 1 https://github.com/jesusmoralesrodriguez925-spec/chronocode.git
cd chronocode && bash install.sh
```

install.sh instala lo que falte (pide confirmación antes de usar pkg), descarga las dependencias y crea el comando chronocode. Luego escribe chronocode para empezar.

La primera vez, ChronoCode te pide tu API Key y la guarda en un archivo .env local, con permisos solo para tu usuario.

## Primeros pasos

1. Añade tu clave: /key add GEMINI_API_KEY TU_CLAVE.
2. Revisa los modelos disponibles: /modelo lista gemini.
3. Escribe tu primera petición, por ejemplo: crea un script saludo.py que pida tu nombre.

## Proveedores de IA

ChronoCode funciona con tu propia clave. Cada clave se añade con /key add NOMBRE CLAVE, y /modelo lista NOMBRE muestra los modelos que tu clave puede usar.

Proveedor
Gemini
Variable de clave
GEMINI_API_KEY
Probado con clave real
Sí
Groq
GROQ_API_KEY
Sí
OpenAI
OPENAI_API_KEY
Sí
Meta AI
LLAMA_API_KEY
Sí
Anthropic
ANTHROPIC_API_KEY
Pendiente
OpenRouter
OPENROUTER_API_KEY
Pendiente
Mistral AI
MISTRAL_API_KEY
Pendiente
Perplexity
PERPLEXITY_API_KEY
Pendiente
Grok (xAI)
XAI_API_KEY
Pendiente
DeepSeek
DEEPSEEK_API_KEY
Pendiente
Hugging Face
HUGGINGFACE_API_KEY
Pendiente

Un modelo más grande suele dar mejores resultados, pero gasta más cuota de tu clave.

## Comandos

Escribe / para ver el menú. Estos son los comandos principales:

Comando
Qué hace
/key add NOMBRE CLAVE · /key del NOMBRE
Añade o borra la clave de un proveedor
/modelo lista PROVEEDOR
Muestra los modelos disponibles para tu clave
/rewind [N]
Deshace el último cambio, o los últimos N de la sesión
/mcp
Usa el servicio MCP de GitHub (solo lectura)
/memory · /remember TEXTO
Muestra y guarda lo que quieres recordar
/plan TAREA
Propone un plan sin ejecutar nada
/mapa
Mapa de clases y funciones del proyecto
/skills · /skills nuevo NOMBRE
Lista o crea tus skills (instrucciones en texto)
/diff
Muestra los cambios de git
/file RUTA
Carga un archivo en la conversación
/help · /clear · /exit
Ayuda, borra el chat, o sale

Los comandos que empiezan con ! se ejecutan directamente en Termux, sin pasar por el modelo: !ls, !git status. !cd cambia la carpeta de trabajo del agente.

## Comandos personalizados y skills

**Comandos personalizados.** Creas un comando con tus instrucciones y lo usas como cualquier otro:
/comando nuevo revisar-log
Descripción: revisa el último log y resume los errores
Instrucciones: lee registro.log, agrupa los errores por tipo y dime cuál parece el más grave.
FIN
Después, escribes `/revisar-log` (o `/revisar-log app.py` para pasar un argumento). El agente recibe esas instrucciones y trabaja con sus herramientas y confirmaciones de siempre. Un comando personalizado no ejecuta código por sí mismo.

Gestión: `/comando lista` y `/comando borrar NOMBRE`. Al escribir `/`, tus comandos aparecen en el menú marcados con «(tuyo)»; selecciónalos y se ejecutan. Se guardan en `~/.chronocode/comandos.json`.

**Skills.** Un skill son instrucciones que el agente carga cuando la tarea lo pide:
/skills nuevo mi-estilo
Escribes la descripción y las instrucciones directamente en el chat, y terminas con `FIN`. Para cambiar uno existente: `/skills editar mi-estilo`.

## Herramientas del agente

Herramienta
Qué hace
Confirmación
Leer
Lee archivos del proyecto
No
Crear y editar
Crea o cambia archivos
Sí
Borrar
Borra archivos dentro del proyecto
Sí
Comandos y pruebas
Ejecuta comandos y pruebas; si fallan, corrige hasta 3 veces
Sí
Verificación
Revisa la sintaxis de los archivos Python que cambian
No

MCP

Por ahora, ChronoCode solo usa el servicio MCP de GitHub, en modo de lectura:
/mcp add github https://api.githubcopilot.com/mcp/
/mcp iniciar github
Después, menciónalo con @github en tu petición. El agente solo ofrece al modelo las herramientas de lectura de GitHub. Más servicios llegarán después.

## Servicios MCP

ChronoCode puede usar herramientas de servicios externos mediante el estándar MCP. Hoy hay tres servicios:

| Servicio | Para qué sirve | Qué necesita |
|---|---|---|
| `filesystem` | Leer y gestionar archivos de la carpeta actual | Nada |
| `github` | Repositorios, issues, pull requests y más | `GITHUB_TOKEN` en `.env` o `/mcp token github` |
| `web-search` | Búsqueda en internet con Brave Search | `BRAVE_API_KEY` en `.env` |

Para conectar uno:
/mcp iniciar github
Después, menciónalo con `@` en tu petición: `@github lista mis repositorios`.

**Lectura y escritura:**
- Las herramientas de **lectura** (listar, buscar, consultar) se ejecutan sin pedir confirmación.
- Las herramientas de **escritura** (crear, modificar, borrar o enviar algo) siempre muestran el nombre de la herramienta y sus datos, y piden `s` antes de ejecutarse. Con `N`, no se ejecutan.

La primera vez que se inicia un servicio, `npx` puede tardar más de 20 segundos porque descarga el paquete. Si pasa, vuelve a intentarlo.

## Seguridad

• Carpeta de trabajo: solo escribe y borra dentro de la carpeta desde la que lo abriste.
• Archivos sensibles: no toca .env, .ssh, .git, .netrc, .aws ni .gnupg.
• Comandos peligrosos: una lista bloquea comandos como rm -rf /, mkfs, sudo o curl | sh.
• Confirmación: ningún cambio en archivos se aplica sin tu s.
• Claves: si tu mensaje parece contener una clave, ChronoCode pregunta antes de enviarlo al modelo.

Estas protecciones reducen el riesgo, pero no reemplazan tu criterio: revisa cada cambio antes de aceptarlo.

## Límites conocidos

• Los modelos pueden equivocarse. Por eso cada cambio pasa por tu confirmación y se puede deshacer.
• La red móvil puede cortarse. ChronoCode reintenta, pero una tarea larga puede quedar a medias. Repite la petición.
• Solo Termux en Android. No funciona en Windows, macOS ni Linux de escritorio.
• Verificación solo en Python. Otros lenguajes están en desarrollo.
• /rewind deshace lo que hizo el agente en la sesión actual. Los cambios de sesiones anteriores quedan en el registro, pero no se deshacen con el comando.
• Los planes gratuitos de los proveedores tienen límites por minuto o por día.

## En los medios

- **UNDERCODE NEWS, 4 de diciembre de 2026.** Presenta ChronoCode 2.0 como un agente de código abierto que lleva el desarrollo asistido por IA a Android a través de Termux, con soporte para varios proveedores (BYOK). Señala como limitación actual que las herramientas MCP que recibe el modelo son de lectura, sin operaciones de escritura. [Leer el artículo](https://undercodenews.com/chronocode-20-brings-an-open-source-ai-coding-agent-to-android-termux-with-mcp-automatic-repairs-and-byok-support-video/)
- **UNDERCODE NEWS, 11 de diciembre de 2026.** Destaca la verificación de sintaxis automática tras cada archivo, con hasta tres intentos de corrección, el mapeo de proyectos y las skills personalizadas. Lo describe como un paso significativo para hacer de Termux un entorno de desarrollo con IA más capaz. [Leer el artículo](https://undercodenews.com/chronocode-200-just-turned-a-termux-terminal-agent-into-a-more-complete-ai-coding-environment-video/)

## Próximos pasos

- **Operaciones de escritura por MCP.** Hoy el modelo recibe solo herramientas MCP de lectura. Las de escritura se añadirán con confirmación previa, igual que los cambios en tus archivos. No tenemos fecha fija.
- **Otros lenguajes en la verificación de sintaxis.** Hoy solo Python.
- **Más proveedores probados con clave real.** Hoy están probados Gemini, Groq, OpenAI y Meta AI.

## Donaciones

ChronoCode es gratuito. Si te resulta útil, puedes apoyarlo con USDT en la red BEP20:

0xe10D30B2914B49d28C8a4BE47e10D9FF61dbeE83

Envía solo USDT por BEP20. Otras redes pueden provocar la pérdida de los fondos.

## Licencia

Distribuido bajo licencia MIT.
