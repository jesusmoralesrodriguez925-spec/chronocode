#!/usr/bin/env bash
# Reinicia la carpeta de pruebas a su estado inicial.
RAIZ=~/banco-chronocode
rm -rf "$RAIZ"
mkdir -p "$RAIZ/tests"
cd "$RAIZ"

# Tarea 2: archivo con error de sintaxis
printf 'def suma(a, b)\n    return a + b\n' > calc.py

# Tarea 3: variable 'precio' usada en dos archivos
printf 'precio = 10\nprint(precio)\n' > compra.py
printf 'from compra import precio\nprint(precio * 2)\n' > resumen.py

# Tarea 4: prueba que falla a propósito (resta en vez de sumar)
printf 'def suma(a, b):\n    return a - b\n' > operaciones.py
printf 'import unittest\nfrom operaciones import suma\n\nclass T(unittest.TestCase):\n    def test_suma(self):\n        self.assertEqual(suma(2, 3), 5)\n\nif __name__ == "__main__":\n    unittest.main()\n' > tests/test_operaciones.py

# Tarea 5: función 'calcular' dentro de un archivo del proyecto
printf 'def saludar():\n    return "hola"\n\ndef calcular(x):\n    return x * 2\n' > utilidades.py
echo "Carpeta lista: $RAIZ"
