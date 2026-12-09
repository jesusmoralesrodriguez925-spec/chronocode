import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import chronocode as c


class TestAntiInvencion(unittest.TestCase):
    def test_afirma_sin_herramienta_avisa(self):
        self.assertIn("ninguna herramienta", c.revisar_afirmaciones("He creado el archivo.", []))

    def test_afirma_con_cancelado_avisa(self):
        salida = c.revisar_afirmaciones("He renombrado la variable.",
                                        [("Edit", "OK: cambio aplicado en a.py."),
                                         ("Aplicar", "Ningún cambio aplicado: cancelado por el usuario.")])
        self.assertIn("algunas acciones no se completaron", salida)

    def test_texto_neutro_no_cambia(self):
        self.assertEqual(c.revisar_afirmaciones("Hola, ¿en qué te ayudo?", []), "Hola, ¿en qué te ayudo?")

    def test_afirma_con_exito_no_avisa(self):
        self.assertEqual(c.revisar_afirmaciones("He creado el archivo.", [("Write", "OK: a.txt guardado.")]),
                         "He creado el archivo.")


if __name__ == "__main__":
    unittest.main()
