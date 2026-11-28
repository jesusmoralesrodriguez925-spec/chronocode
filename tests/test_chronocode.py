import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import chronocode as c  # noqa: E402


class TestSeguridad(unittest.TestCase):
    def test_rm_rf_raiz_bloqueado(self):
        self.assertIsNotNone(c.es_prohibido("rm -rf /"))

    def test_sudo_bloqueado(self):
        self.assertIsNotNone(c.es_prohibido("sudo apt update"))

    def test_comando_normal_permitido(self):
        self.assertIsNone(c.es_prohibido("ls -la"))


class TestRutas(unittest.TestCase):
    def setUp(self):
        self.anterior = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.anterior)
        self.tmp.cleanup()

    def test_archivo_dentro_permitido(self):
        self.assertTrue(c.ruta_permitida("a.txt")[0])

    def test_ruta_fuera_bloqueada(self):
        self.assertFalse(c.ruta_permitida("../fuera.txt")[0])

    def test_env_bloqueado(self):
        self.assertFalse(c.ruta_permitida(".env")[0])


class TestErrores(unittest.TestCase):
    def test_clave_invalida(self):
        self.assertIn("API Key", c.explicar_error("HTTP 401: invalid api key"))

    def test_sin_conexion(self):
        self.assertIn("conexión", c.explicar_error("Max retries exceeded"))

    def test_limite_de_uso(self):
        self.assertIn("límite", c.explicar_error("HTTP 429: rate limit"))

    def test_error_desconocido_no_muestra_tecnico(self):
        self.assertNotIn("Traceback", c.explicar_error("algo raro"))


class TestTextos(unittest.TestCase):
    def test_lenguaje_por_extension(self):
        self.assertEqual(c.lenguaje_de("app.py"), "python")

    def test_extension_desconocida(self):
        self.assertEqual(c.lenguaje_de("archivo.xyz"), "text")

    def test_bloque_sin_lenguaje_queda_como_text(self):
        salida = c.marcar_bloques_sin_lenguaje("```\nhola\n```")
        self.assertIn("```text", salida)

    def test_bloque_con_lenguaje_se_conserva(self):
        salida = c.marcar_bloques_sin_lenguaje("```go\npackage main\n```")
        self.assertIn("```go", salida)


class TestMemoria(unittest.TestCase):
    def setUp(self):
        self.original = c.RUTA_MEMORIA
        self.tmp = tempfile.TemporaryDirectory()
        c.RUTA_MEMORIA = Path(self.tmp.name) / "Chrono.md"

    def tearDown(self):
        c.RUTA_MEMORIA = self.original
        self.tmp.cleanup()

    def test_recordar_y_leer(self):
        c.recordar("mi lenguaje favorito es Python")
        self.assertIn("mi lenguaje favorito es Python", c.leer_memoria())

    def test_memoria_llega_al_prompt(self):
        c.recordar("prefiero respuestas cortas")
        self.assertIn("prefiero respuestas cortas", c.memoria_para_prompt())


if __name__ == "__main__":
    unittest.main()
