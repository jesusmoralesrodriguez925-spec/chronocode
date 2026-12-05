# Política de seguridad

## Versiones soportadas

Solo la última versión publicada recibe correcciones de seguridad.

| Versión | Soportada |
|---------|-----------|
| 2.x     | Sí        |
| 1.x     | No        |

## Reportar una vulnerabilidad

**No abras un Issue público para reportar vulnerabilidades**, porque expondría a los usuarios antes de que exista una corrección.

Envía el reporte por correo a **jesusmoralesrodriguez925@gmail.com** con el asunto `[SEGURIDAD] ChronoCode: descripción breve`.

Incluye, en la medida de lo posible:

- El componente afectado (archivo, función o comando) y la versión.
- Los pasos para reproducir el problema y el sistema operativo.
- El impacto potencial y, si lo tienes, una prueba de concepto.

## Plazos

| Etapa | Plazo objetivo |
|-------|----------------|
| Acuse de recibo | 48 horas |
| Confirmación o descarte | 7 días |
| Corrección y publicación | Según la gravedad y la complejidad |

Te pedimos que no hagas público el detalle hasta que exista una corrección o acordemos un plazo. Si el reporte es válido, lo reconoceremos en las notas de la versión, salvo que prefieras permanecer anónimo.

## Alcance

Son de interés los problemas que afecten a:

- La ejecución de comandos: evasión de la lista de comandos peligrosos o de la confirmación del usuario.
- La escritura o el borrado de archivos fuera del directorio de trabajo, o en rutas sensibles.
- La exposición de API Keys, del archivo `.env` o de otros secretos del usuario.
- La inyección de instrucciones a través de las respuestas del modelo o de los archivos procesados.
- El servidor local (`/servir`): acceso a archivos ocultos o fuera de la carpeta del proyecto.
- La instalación (`install.sh`) y la configuración del alias global.

No son de interés, salvo impacto de seguridad demostrable, las limitaciones conocidas de las capas heurísticas (lista de comandos peligrosos y revisión de intenciones), que reducen el riesgo pero no son un aislamiento completo, ni los fallos de los proveedores de IA de terceros.

## Recomendaciones para usuarios

- Lee cada cambio y cada comando antes de confirmarlo.
- No compartas tu archivo `.env` ni lo subas a un repositorio.
- Usa claves de API con los permisos mínimos y revócalas si sospechas que se expusieron.
- Mantén ChronoCode actualizado.

## Reconocimientos

Quienes reporten vulnerabilidades válidas y lo deseen aparecerán aquí, en orden cronológico.
