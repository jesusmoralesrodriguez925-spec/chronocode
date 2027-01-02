<div align="center">

<img src="assets/logos/chronocode.svg" alt="ChronoCode" width="150">

# ChronoCode

**El copiloto de IA para tu bolsillo.**
ChronoCode es un agente de programación de bolsillo: funciona en tu teléfono con Termux, usa tu propia clave de IA y te pide confirmación antes de tocar tus archivos. No reemplaza a tu PC; te ayuda cuando no la tienes a mano.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-22c55e?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Termux](https://img.shields.io/badge/Termux-Android-22c55e?style=flat-square&logo=android&logoColor=white)](#instalación)

<a href="https://jesusmoralesrodriguez925-spec.github.io/chronocode-web/"><b>Web</b></a> &nbsp;·&nbsp;
<a href="https://t.me/chronocode_dv"><b>Telegram</b></a> &nbsp;·&nbsp;
<a href="https://x.com/chronocodedv"><b>X</b></a> &nbsp;·&nbsp;
<a href="https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues"><b>Reportar un problema</b></a>

</div>

---

## Qué es

ChronoCode es un agente de programación para Termux, en Android. Le escribes lo que necesitas en lenguaje natural, como a un compañero: «arregla este error», «revisa este log», «crea un bot pequeño».

Funciona con tu propia clave de API. Tu código y tus peticiones solo se envían al proveedor de IA que elijas. No hay cuentas ni servidores propios del proyecto.

## Para qué sirve

ChronoCode está pensado para **tareas tácticas desde el móvil**: cosas pequeñas y rápidas que necesitas resolver sin tener la PC a mano.

| ChronoCode (Termux) | Agente de escritorio |
|---|---|
| Arreglar un script o un error puntual | Refactorizar un repositorio grande |
| Revisar un log mientras estás fuera | Diseñar una arquitectura compleja |
| Crear un bot o una página pequeña | Trabajar en varios proyectos a la vez |
| Preparar un texto o una idea en el transporte | Sesiones largas con mucho contexto |

## Casos de uso

- **Arreglar un bug desde el móvil.** Pega el error, revisa el cambio propuesto, confirma con `s` y pide que ejecute las pruebas.
- **Revisar un log.** Usa `!tail -50 registro.log` y pide un resumen de lo que falló.
- **Crear un bot de Telegram pequeño.** Describe lo que necesitas, revisa el archivo y ejecútalo con `!python3 bot.py`.
- **Recordar algo entre sesiones.** Con `/remember` guardas lo importante para la próxima vez.

## Instalación

Requisitos: Termux y conexión a internet.

```bash
pkg install -y python git
git clone --depth 1 https://github.com/jesusmoralesrodriguez925-spec/chronocode.git
cd chronocode && bash install.sh
```

`install.sh` instala lo que falte (pide confirmación antes de usar `pkg`), descarga las dependencias y crea el comando `chronocode`. Luego escribe `chronocode` para empezar.

La primera vez, ChronoCode te pide tu clave de API y la guarda en un archivo `.env` local, con permisos solo para tu usuario.

## Primeros pasos

1. Añade tu clave: `/key add GEMINI_API_KEY TU_CLAVE`
2. Revisa los modelos disponibles: `/modelo lista gemini` (y elige otro con `/modelo usar gemini MODELO` si quieres)
3. Escribe tu primera petición, por ejemplo: `crea un script saludo.py que pida tu nombre`

## Cómo funciona

1. **Envía tu petición** al modelo que elegiste, junto con la memoria y, si existe, el mapa del proyecto.
2. **El modelo decide qué necesita:** leer, buscar, crear o editar archivos, o ejecutar un comando.
3. **Lo que cambia algo pide confirmación.** Ves el cambio exacto y solo se aplica con tu `s`. Con `N` no pasa nada.
4. **Verifica lo que escribe.** Cada archivo Python que cambia se revisa al momento (✓ o ✗). Al terminar, se revisan otra vez los archivos modificados.
5. **Corrige si algo falla.** Si una prueba o un comando falla, intenta corregir y repetir, hasta 3 veces, siempre con tu confirmación.
   Si pediste renombrar algo, comprueba al final que el nombre viejo ya no aparece en los archivos editados; si queda alguno, pide al modelo que lo termine (una vez) y, si sigue, te lo avisa con el archivo y la línea.
6. **Revisa su propia respuesta.** Si el texto dice que hizo algo que ninguna herramienta confirmó, ChronoCode lo avisa al final.
7. **Deja registro y se puede deshacer.** Cada acción queda anotada con fecha en `~/.chronocode/acciones.log`. Con `/rewind` deshaces la última acción, y con `/rewind N` las últimas N.

Si el proveedor pide esperar por el límite de uso (error 429) un minuto o menos, ChronoCode espera y reintenta. Si el modelo genera mal una llamada a herramienta (error `tool_use_failed` de Groq), repite la petición hasta 2 veces. Si aun así no responde, pasa al siguiente proveedor que tengas configurado y te dice por qué falló el anterior.

## Proveedores de IA

ChronoCode funciona con tu propia clave. Cada clave se añade con `/key add NOMBRE CLAVE`, `/modelo lista NOMBRE` muestra los modelos disponibles para tu clave y `/modelo usar NOMBRE MODELO` elige uno (se guarda en `~/.chronocode/config.json`).

| Proveedor | Logo | Variable de clave | Probado con clave real |
|---|:---:|---|:---:|
| Gemini | <img src="assets/logos/googlegemini.svg" width="28" alt="Gemini"> | `GEMINI_API_KEY` | Sí |
| Groq | <img src="assets/logos/groq-original.png" width="48" alt="Groq"> | `GROQ_API_KEY` | Sí |
| OpenAI | <img src="assets/logos/openai-oficial.svg" width="28" alt="OpenAI"> | `OPENAI_API_KEY` | Sí |
| Meta AI | <img src="assets/logos/meta.svg" width="28" alt="Meta AI"> | `LLAMA_API_KEY` | Sí |
| Anthropic | <img src="assets/logos/anthropic-original.png" width="28" alt="Anthropic"> | `ANTHROPIC_API_KEY` | Pendiente |
| OpenRouter | <img src="assets/logos/openrouter.svg" width="28" alt="OpenRouter"> | `OPENROUTER_API_KEY` | Pendiente |
| Mistral AI | <img src="assets/logos/mistralai.svg" width="28" alt="Mistral AI"> | `MISTRAL_API_KEY` | Pendiente |
| Perplexity | <img src="assets/logos/perplexity.svg" width="28" alt="Perplexity"> | `PERPLEXITY_API_KEY` | Pendiente |
| Grok (xAI) | <img src="assets/logos/xai-original.png" width="48" alt="Grok (xAI)"> | `XAI_API_KEY` | Pendiente |
| DeepSeek | <img src="assets/logos/deepseek.svg" width="28" alt="DeepSeek"> | `DEEPSEEK_API_KEY` | Pendiente |
| Hugging Face | <img src="assets/logos/huggingface.svg" width="28" alt="Hugging Face"> | `HUGGINGFACE_API_KEY` | Pendiente |

Un modelo más grande suele dar mejores resultados, pero gasta más cuota de tu clave.

## Comandos

Escribe `/` para ver el menú. Los principales:

| Comando | Qué hace |
|---|---|
| `/key add NOMBRE CLAVE` · `/key del NOMBRE` | Añade o borra la clave de un proveedor |
| `/modelo lista PROVEEDOR` | Muestra los modelos disponibles para tu clave |
| `/modelo usar PROVEEDOR MODELO` | Elige el modelo de ese proveedor (con `predeterminado` vuelve al de fábrica) |
| `/rewind [N]` | Deshace el último cambio, o los últimos N de la sesión |
| `/mcp` · `/mcp iniciar NOMBRE` · `/mcp desconectar NOMBRE` | Muestra el estado de los servicios, conecta o desconecta uno |
| `/memory` · `/remember TEXTO` | Muestra la memoria (con su ruta y la fecha del último cambio) o guarda una línea nueva |
| `/memory borrar` · `/memory borrar N` | Lista tus recuerdos o borra uno (pide tu `s`) |
| `/init` | Crea `CHRONO.md` con el resumen de la carpeta del proyecto (pide tu `s`) |
| `/plan TAREA` | Propone un plan sin ejecutar nada |
| `/mapa` | Mapa de clases y funciones del proyecto |
| `/skills` · `/skills nuevo NOMBRE` · `/skills editar NOMBRE` | Lista, crea o edita skills dentro del chat |
| `/skills borrar NOMBRE` | Borra un skill (pide tu `s` antes) |
| `/comando lista` · `/comando nuevo NOMBRE` · `/comando borrar NOMBRE` | Gestiona tus comandos personalizados |
| `/tokens` · `/tokens limite N` | Consumo de tokens y tope por sesión |
| `/diff` | Muestra los cambios de git |
| `/file RUTA` | Carga un archivo en la conversación |
| `/help` · `/clear` · `/exit` | Ayuda, borra el chat o sale |

Los comandos que empiezan con `!` se ejecutan directamente en Termux, sin pasar por el modelo: `!ls`, `!git status`. Con `!cd RUTA` cambias la carpeta donde se ejecutan.

## Memoria

ChronoCode tiene dos memorias, y se usan juntas en cada petición:

- **Personal (`~/Chrono.md`)**: preferencias y datos que el agente debe recordar siempre. Se guarda con `/remember TEXTO` y se revisa con `/memory`. Para borrar un recuerdo: `/memory borrar` lista los recuerdos, y `/memory borrar N` borra el número N (pide tu `s`).
- **Del proyecto (`CHRONO.md`)**: un resumen de la carpeta de trabajo. Se crea con `/init`, que revisa la estructura, los tipos de archivo, si hay pruebas y el inicio del README. No copia contenido de otros sitios.

Ambas memorias pasan al modelo, así que conviene guardar preferencias y contexto, no datos falsos.

## Acceso a tus archivos

El agente puede **leer** cualquier carpeta de tu teléfono, incluida tu carpeta personal. **Escribir o borrar** también puede hacerlo en cualquier carpeta, pero cada cambio pide tu `s` antes de ejecutarse, y queda una copia para deshacerlo con `/rewind`.

Siempre quedan bloqueados, en lectura y en escritura: los archivos con claves (`.env`, claves privadas), la carpeta `.ssh` y los repositorios `.git`. También los comandos peligrosos (borrar la raíz, `sudo`, reinicios y descargas que se ejecutan directamente).

## Comandos personalizados y skills

**Comandos personalizados.** Guardas una petición con un nombre y la usas como cualquier otro comando:

```
/comando nuevo revisar-log
Descripción: revisa el último log y resume los errores
Escribe las instrucciones. Cuando termines, escribe FIN en una línea sola.
Lee registro.log, agrupa los errores por tipo y dime cuál parece el más grave.
FIN
```

Después escribes `/revisar-log` (o `/revisar-log app.py` para pasar un argumento). Aparece en el menú de `/` marcado como «(tuyo)». Un comando personalizado no ejecuta código por sí mismo: usa las herramientas y confirmaciones de siempre. Se guardan en `~/.chronocode/comandos.json`.

**Skills.** Son instrucciones que el agente carga cuando la tarea coincide con su descripción. Se crean dentro del chat con `/skills nuevo NOMBRE` y terminan con `FIN`. Son solo texto: nunca ejecutan código.

**Importar skills desde YouSkills.** Descarga un skill en formato `.md` o `.txt` desde la [app YouSkills](https://youskills.ai.studio) y guárdalo en tu carpeta de descargas. Después, en ChronoCode:
/skills importar ~/storage/downloads/revisar-log-android.md
ChronoCode muestra el nombre, la descripción y el contenido completo, y pide tu `s` antes de guardarlo. Con `N`, no se guarda nada. Los skills importados se usan igual que los creados con `/skills nuevo`.

Para borrar un skill: `/skills borrar revisar-log-android`. Antes de borrarlo, ChronoCode pide tu `s`. Solo borra skills de su carpeta; nunca toca otros archivos.

## Herramientas del agente

| Herramienta | Qué hace | Confirmación |
|---|---|:---:|
| Leer | Lee archivos del proyecto | No |
| Crear y editar | Crea o cambia archivos | Sí |
| Borrar | Borra archivos dentro del proyecto | Sí |
| Comandos y pruebas | Ejecuta comandos y pruebas; si fallan, corrige hasta 3 veces | Sí |
| Verificación | Revisa la sintaxis de los archivos Python que cambian | No |

## Servicios MCP de lectura y escritura

ChronoCode conecta servicios externos mediante el estándar MCP. Los servicios pueden **leer y escribir**:

- **Lectura** (listar, buscar, consultar): se ejecuta directamente, sin preguntar.
- **Escritura** (crear, modificar, borrar o enviar algo): ChronoCode muestra el nombre de la acción y todos sus datos, y se ejecuta **solo si respondes `s`**. Con `N` no pasa nada.

| Servicio | Logo | Lectura y escritura | Qué necesita |
|---|:---:|---|---|
| `github` | <img src="assets/logos/github.svg" width="24" alt="GitHub"> | Repositorios, issues, pull requests | Token de GitHub (`/mcp token github`) |
| `filesystem` | <img src="assets/logos/filesystem.svg" width="24" alt="Filesystem"> | Leer y escribir archivos de la carpeta actual | Nada |
| `web-search` | <img src="assets/logos/web-search.svg" width="24" alt="Búsqueda web"> | Búsqueda en internet con Brave Search | `BRAVE_API_KEY` en `.env` |

Para conectar uno: `/mcp iniciar NOMBRE`. Al conectarlo por primera vez, ChronoCode te pide lo necesario (por ejemplo, la clave de Brave Search, con las instrucciones para conseguirla) y la guarda en `.env` sin que tengas que editar nada. Desde ese momento, el servicio se conecta solo cada vez que abres ChronoCode, sin mensajes. Para dejar de conectarlo: `/mcp desconectar NOMBRE`.

Los servicios de `filesystem` y `web-search` se instalan una sola vez en tu carpeta de ChronoCode. Después arrancan rápido.

Menciona un servicio con `@` en tu petición:

- `@github lista mis repositorios` (lectura, sin confirmación)
- `@github crea un issue de prueba en chronocode` (escritura, pide tu `s`)

La primera vez que se inicia un servicio, `npx` puede tardar más de 20 segundos. Si pasa, repite el intento. Las versiones de los paquetes están fijadas para no descargar una versión nueva sin que lo sepas.

## Seguridad

- **Carpeta de trabajo:** solo escribe y borra dentro de la carpeta desde la que lo abriste. No funciona desde tu carpeta personal.
- **Archivos sensibles:** no lee ni escribe `.env`, `.ssh`, `.git`, `.netrc`, `.aws` ni `.gnupg`.
- **Comandos peligrosos:** una lista bloquea comandos como `rm -rf /`, `mkfs`, `sudo` o `curl | sh`.
- **Claves:** si tu mensaje parece contener una clave, ChronoCode pregunta antes de enviarlo al modelo, y oculta las claves que aparezcan en los resultados.
- **Confirmación:** ningún cambio en archivos ni ninguna escritura en servicios externos se aplica sin tu `s`.

Estas protecciones reducen el riesgo, pero no reemplazan tu criterio: revisa cada cambio antes de aceptarlo.

## Consumo de tokens

ChronoCode registra el consumo real de cada petición que devuelve el proveedor, en `~/.chronocode/uso.jsonl`. No se envía a ningún servidor.

- **`/tokens`** muestra el consumo de la sesión actual y el total guardado, por proveedor.
- **`/tokens limite N`** fija un tope de tokens por sesión. Al superarlo, la siguiente petición se bloquea con un aviso. `/tokens limite 0` lo quita.
- La barra inferior muestra el contador de la sesión, y se actualiza al terminar cada petición.

El límite se comprueba después de cada respuesta: una petición en curso siempre termina.

## Modo no interactivo

Para una sola petición, sin entrar al chat:

```bash
chronocode -p "lee chronocode.py y dime cuántas funciones tiene"
```

Las confirmaciones de cambios siguen pidiendo tu `s`. Solo el benchmark responde automáticamente, con una variable de entorno que existe únicamente durante su ejecución.

## Benchmark reproducible

`benchmark/benchmark.py` ejecuta 5 tareas típicas de Termux, cada una 5 veces, en carpetas temporales:

| Tarea | Qué pide |
|---|---|
| T1 sintaxis | Corregir un error de sintaxis en una función |
| T2 log | Contar errores en un log y guardar el número |
| T3 script | Crear un script que sume dos números |
| T4 renombrar | Renombrar una variable en dos archivos |
| T5 csv | Convertir un CSV a JSON |

Cada tarea tiene una comprobación automática, así que el acierto no depende de opiniones. El resultado se guarda en `benchmark/resultados.csv`, y los fallos se separan en dos tipos: del agente o de proveedor (cuota o conexión).

```bash
python3 benchmark/benchmark.py
```

**Resultado de referencia** (diciembre de 2026, proveedor Gemini, 5 tareas × 5 repeticiones):

| Tarea | Aciertos | Fallos del agente |
|---|:---:|:---:|
| T1 sintaxis | 5/5 | 0 |
| T2 log | 4/5 | 0 |
| T3 script | 5/5 | 0 |
| T4 renombrar | 5/5 | 0 |
| T5 csv | 5/5 | 0 |

**Total: 24 de 25 aciertos.** El único fallo fue de proveedor (cuota), no del agente. Es una sola ejecución con un solo proveedor: los resultados cambian con el modelo y la fecha. Repítelo en tu teléfono para comprobarlo.

Consume cuota del proveedor: unas 25 ejecuciones de 4 000 a 12 000 tokens de entrada cada una.

## Límites conocidos

- Los modelos pueden equivocarse. Por eso cada cambio pasa por tu confirmación y se puede deshacer.
- La red móvil puede cortarse. ChronoCode reintenta, pero una tarea larga puede quedar a medias. Repite la petición.
- Solo funciona en Termux, en Android. No hay versión para Windows, macOS ni Linux de escritorio.
- La verificación de sintaxis es solo para Python. Otros lenguajes están en desarrollo.
- `/rewind` deshace lo que hizo el agente en la sesión actual. Los cambios de sesiones anteriores quedan en el registro, pero no se revierten con el comando.
- Los planes gratuitos de los proveedores tienen límites por minuto o por día.

## En los medios

- **UNDERCODE NEWS, 4 de diciembre de 2026.** Presenta ChronoCode 2.0 como un agente de código abierto que lleva el desarrollo asistido por IA a Android a través de Termux, con soporte para varios proveedores (BYOK). Señala como limitación que las herramientas MCP que recibía el modelo eran de lectura. [Leer el artículo](https://undercodenews.com/chronocode-20-brings-an-open-source-ai-coding-agent-to-android-termux-with-mcp-automatic-repairs-and-byok-support-video/)
- **UNDERCODE NEWS, 11 de diciembre de 2026.** Destaca la verificación de sintaxis automática tras cada archivo, con hasta tres intentos de corrección, el mapeo de proyectos y las skills personalizadas. Lo describe como un paso significativo para hacer de Termux un entorno de desarrollo con IA más capaz. [Leer el artículo](https://undercodenews.com/chronocode-200-just-turned-a-termux-terminal-agent-into-a-more-complete-ai-coding-environment-video/)

## Próximos pasos

- Otros lenguajes en la verificación de sintaxis. Hoy solo Python.
- Más proveedores probados con clave real. Hoy están probados Gemini, Groq, OpenAI y Meta AI.
- Más servicios MCP de lectura y escritura. Hoy son GitHub, filesystem y búsqueda web.

## Contribuir

Las contribuciones son bienvenidas. Lee primero [CONTRIBUTING.md](CONTRIBUTING.md) y el [acuerdo de colaborador (CLA)](CLA.md), que el bot te pedirá firmar en tu primer Pull Request.

## Contacto

- Novedades y capturas: [canal de Telegram](https://t.me/chronocode_dv)
- Consultas directas: [@Jes_Dev](https://t.me/Jes_Dev)
- Problemas y sugerencias: [GitHub Issues](https://github.com/jesusmoralesrodriguez925-spec/chronocode/issues)

## Donaciones

ChronoCode es gratuito. Si te resulta útil, puedes apoyarlo con USDT en la red BEP20:

`0xe10D30B2914B49d28C8a4BE47e10D9FF61dbeE83`

Envía solo USDT por BEP20. Otras redes pueden provocar la pérdida de los fondos.

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
