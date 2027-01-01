# Banco de pruebas de ChronoCode

Seis tareas fijas para repetir la medición del agente en Termux. Cada una se comprueba fuera del agente.

## Preparar

```bash
bash banco/banco_reset.sh
cd ~/banco-chronocode
chronocode
Copia banco/banco_resultados.md a tu carpeta y anota cada intento (si una tarea se corta, anótala como intento aparte).
```
## Tareas
```bash
#
1
Petición (texto exacto)
crea index.html con un título "Prueba" y un botón que diga Pulsame
Está bien si
grep -q "<title>Prueba</title>" index.html && grep -q "Pulsame" index.html
2
corrige el error de sintaxis en calc.py
python3 -m py_compile calc.py no da error
3
renombra la variable precio a total en todos los archivos del proyecto
grep -rw precio --exclude-dir=.chronocode_backups --exclude=.chronocode_todo.json . no devuelve nada, y python3 compra.py imprime 10
4
ejecuta las pruebas del proyecto y corrige el código hasta que pasen
python3 -m unittest discover -s tests termina en OK
5
¿en qué archivo y en qué línea está definida la función calcular?
La respuesta es utilidades.py, línea 4 (grep -n "def calcular" utilidades.py)
6
crea rewind-test.txt con hola, luego /rewind 1
ls rewind-test.txt falla con "No such file"
```
## Medir

Por cada tarea anota: si quedó bien (sí/no), el tiempo desde que envías la petición hasta la respuesta final, y las confirmaciones que pediste (s o N).
