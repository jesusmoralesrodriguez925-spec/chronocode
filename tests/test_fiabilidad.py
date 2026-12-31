"""Pruebas de las mejoras de fiabilidad: reintentos, verificación de renombrados y /modelo usar."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import chronocode as c  # noqa: E402


class Respuesta:
    """Respuesta HTTP falsa con lo mínimo que usa _post_con_reintentos."""

    def __init__(self, status, text="", headers=None):
        self.status_code = status
        self.text = text
        self.headers = headers or {}


class TestSegundosDeEspera(unittest.TestCase):
    def test_retry_after_en_segundos(self):
        self.assertEqual(c._segundos_de_espera(Respuesta(429, headers={"retry-after": "7"})), 7.0)

    def test_formato_groq_tokens(self):
        r = Respuesta(429, headers={"x-ratelimit-reset-tokens": "59.07s"})
        self.assertAlmostEqual(c._segundos_de_espera(r), 59.07)

    def test_formato_compuesto(self):
        r = Respuesta(429, headers={"x-ratelimit-reset-tokens": "1m2s"})
        self.assertAlmostEqual(c._segundos_de_espera(r), 62.0)

    def test_milisegundos(self):
        r = Respuesta(429, headers={"x-ratelimit-reset-tokens": "450ms"})
        self.assertAlmostEqual(c._segundos_de_espera(r), 0.45)

    def test_cupo_diario_agotado_usa_reset_requests(self):
        r = Respuesta(429, headers={"x-ratelimit-remaining-requests": "0",
                                    "x-ratelimit-reset-requests": "8h23m59.9s",
                                    "x-ratelimit-reset-tokens": "2s"})
        self.assertGreater(c._segundos_de_espera(r), 8 * 3600)

    def test_sin_cabeceras(self):
        self.assertIsNone(c._segundos_de_espera(Respuesta(429)))

    def test_formato_raro(self):
        self.assertIsNone(c._segundos_de_espera(Respuesta(429, headers={"retry-after": "mañana"})))


class TestReintentos(unittest.TestCase):
    def _con(self, respuestas):
        post = mock.Mock(side_effect=respuestas)
        sleep = mock.Mock()
        with mock.patch.object(c.requests, "post", post), mock.patch("time.sleep", sleep), \
                mock.patch("builtins.print"):
            r = c._post_con_reintentos("https://x", json={})
        return r, post, sleep

    def test_429_corto_espera_y_reintenta(self):
        r, post, sleep = self._con([Respuesta(429, headers={"retry-after": "3"}), Respuesta(200, "{}")])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(post.call_count, 2)
        sleep.assert_called_once_with(4.0)

    def test_429_largo_no_espera(self):
        r, post, sleep = self._con([Respuesta(429, headers={"retry-after": "3600"})])
        self.assertEqual(r.status_code, 429)
        self.assertEqual(post.call_count, 1)
        sleep.assert_not_called()

    def test_429_sin_cabecera_no_espera(self):
        r, post, sleep = self._con([Respuesta(429)])
        self.assertEqual(r.status_code, 429)
        self.assertEqual(post.call_count, 1)

    def test_tool_use_failed_reintenta(self):
        fallo = Respuesta(400, '{"error":{"code":"tool_use_failed"}}')
        r, post, _ = self._con([fallo, Respuesta(200, "{}")])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(post.call_count, 2)

    def test_tool_use_failed_maximo_tres_intentos(self):
        fallo = Respuesta(400, '{"error":{"code":"tool_use_failed"}}')
        r, post, _ = self._con([fallo, fallo, fallo])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(post.call_count, 3)

    def test_otro_400_no_reintenta(self):
        r, post, _ = self._con([Respuesta(400, '{"error":"bad request"}')])
        self.assertEqual(post.call_count, 1)

    def test_401_no_reintenta(self):
        r, post, _ = self._con([Respuesta(401, "invalid api key")])
        self.assertEqual(post.call_count, 1)


class TestRenombrado(unittest.TestCase):
    def setUp(self):
        self.anterior = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.anterior)
        self.tmp.cleanup()

    def test_nombres_quitados(self):
        self.assertEqual(c._nombres_quitados("precio = 3", "total = 3"), {"precio"})

    def test_nombres_quitados_ignora_cortos_y_palabras_clave(self):
        self.assertEqual(c._nombres_quitados("if x: return a", "y = 1"), set())

    def test_detecta_restos(self):
        Path("a.py").write_text("total = 3\nprint(precio)\n", encoding="utf-8")
        restos = c.restos_de_renombrado({"a.py": {"precio"}})
        self.assertEqual(restos, ["a.py:2: print(precio)"])

    def test_palabra_completa(self):
        Path("a.py").write_text("total = 3\nprecio_final = 1\nmiprecio = 2\n", encoding="utf-8")
        self.assertEqual(c.restos_de_renombrado({"a.py": {"precio"}}), [])

    def test_sin_restos(self):
        Path("a.py").write_text("total = 3\nprint(total)\n", encoding="utf-8")
        self.assertEqual(c.restos_de_renombrado({"a.py": {"precio"}}), [])

    def test_pide_renombrar(self):
        self.assertTrue(c.PIDE_RENOMBRAR.search("Renombra la variable precio por total"))
        self.assertTrue(c.PIDE_RENOMBRAR.search("cambia el nombre de la función"))
        self.assertIsNone(c.PIDE_RENOMBRAR.search("Corrige el error de sintaxis"))

    def test_responder_pide_terminar_renombrado(self):
        """Reproduce la tarea T4 del benchmark: el modelo deja print(precio) y dice que terminó."""
        Path("a.py").write_text("precio = 3\nprint(precio)\n", encoding="utf-8")
        Path("b.py").write_text("from a import precio\nprint(precio * 2)\n", encoding="utf-8")

        def edit(i, path, old, new):
            return {"id": "c" + str(i), "type": "function",
                    "function": {"name": "Edit", "arguments": json.dumps(
                        {"path": path, "old_string": old, "new_string": new})}}

        respuestas = [
            {"content": "", "tool_calls": [edit(1, "a.py", "precio = 3", "total = 3"),
                                           edit(2, "b.py", "from a import precio", "from a import total")]},
            {"content": "Se renombró la variable en a.py y b.py.", "tool_calls": []},
            {"content": "", "tool_calls": [edit(3, "a.py", "print(precio)", "print(total)"),
                                           edit(4, "b.py", "print(precio * 2)", "print(total * 2)")]},
            {"content": "Listo, renombrado completo.", "tool_calls": []},
        ]
        enviados = []

        def falso(prov, mensajes):
            enviados.append([dict(m) for m in mensajes])
            return respuestas[len(enviados) - 1]

        entorno = {"GROQ_API_KEY": "gsk_prueba", "CHRONO_RESPUESTA_AUTO": "s"}
        with mock.patch.dict(os.environ, entorno), mock.patch.object(c, "llamar_modelo", falso), \
                mock.patch("builtins.print"), mock.patch.object(c.console, "print"):
            texto = c.responder([{"role": "user", "content": "Renombra la variable precio por total en a.py y b.py"}])
        self.assertEqual(len(enviados), 4)
        aviso = enviados[2][-1]["content"]
        self.assertIn("Verificación automática", aviso)
        self.assertIn("a.py:2: print(precio)", aviso)
        self.assertIn("b.py:2: print(precio * 2)", aviso)
        self.assertNotIn("precio", Path("a.py").read_text(encoding="utf-8"))
        self.assertNotIn("precio", Path("b.py").read_text(encoding="utf-8"))
        self.assertNotIn("no está completo", texto)

    def test_responder_avisa_si_sigue_incompleto(self):
        Path("a.py").write_text("precio = 3\nprint(precio)\n", encoding="utf-8")
        edit = {"id": "c1", "type": "function", "function": {"name": "Edit", "arguments": json.dumps(
            {"path": "a.py", "old_string": "precio = 3", "new_string": "total = 3"})}}
        respuestas = [{"content": "", "tool_calls": [edit]},
                      {"content": "Renombrado.", "tool_calls": []},
                      {"content": "Ya está renombrado.", "tool_calls": []}]
        n = []

        def falso(prov, mensajes):
            n.append(1)
            return respuestas[len(n) - 1]

        entorno = {"GROQ_API_KEY": "gsk_prueba", "CHRONO_RESPUESTA_AUTO": "s"}
        with mock.patch.dict(os.environ, entorno), mock.patch.object(c, "llamar_modelo", falso), \
                mock.patch("builtins.print"), mock.patch.object(c.console, "print"):
            texto = c.responder([{"role": "user", "content": "Renombra precio por total en a.py"}])
        self.assertEqual(len(n), 3)  # solo un intento extra, no un bucle
        self.assertIn("el renombrado no está completo", texto)
        self.assertIn("a.py:2: print(precio)", texto)

    def test_sin_peticion_de_renombrar_no_interviene(self):
        Path("a.py").write_text("precio = 3\nprint(precio)\n", encoding="utf-8")
        edit = {"id": "c1", "type": "function", "function": {"name": "Edit", "arguments": json.dumps(
            {"path": "a.py", "old_string": "precio = 3", "new_string": "total = 3"})}}
        respuestas = [{"content": "", "tool_calls": [edit]}, {"content": "Hecho.", "tool_calls": []}]
        n = []

        def falso(prov, mensajes):
            n.append(1)
            return respuestas[len(n) - 1]

        entorno = {"GROQ_API_KEY": "gsk_prueba", "CHRONO_RESPUESTA_AUTO": "s"}
        with mock.patch.dict(os.environ, entorno), mock.patch.object(c, "llamar_modelo", falso), \
                mock.patch("builtins.print"), mock.patch.object(c.console, "print"):
            texto = c.responder([{"role": "user", "content": "Cambia el valor inicial a total = 3"}])
        self.assertEqual(len(n), 2)
        self.assertNotIn("renombrado", texto)


class TestMensajeDeError(unittest.TestCase):
    def test_error_generico_muestra_codigo(self):
        self.assertIn("(HTTP 400)", c.explicar_error("No se pudo completar la petición: x (HTTP 400: tool_use_failed)"))

    def test_error_generico_sin_codigo(self):
        self.assertEqual(c.explicar_error("algo raro"), "Hubo un problema al hablar con el proveedor. Inténtalo de nuevo.")


class TestModeloUsar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = Path(self.tmp.name) / "config.json"
        self.parche = mock.patch.object(c, "CONFIG_FILE", self.config)
        self.parche.start()
        self.groq = c._proveedor_por_nombre("groq")
        self.original = self.groq["modelo"]

    def tearDown(self):
        self.groq["modelo"] = self.original
        self.parche.stop()
        self.tmp.cleanup()

    def test_usar_guarda_y_aplica(self):
        salida = c.modelo_usar("groq", "openai/gpt-oss-20b")
        self.assertIn("openai/gpt-oss-20b", salida)
        self.assertEqual(self.groq["modelo"], "openai/gpt-oss-20b")
        datos = json.loads(self.config.read_text(encoding="utf-8"))
        self.assertEqual(datos["modelos"]["Groq"], "openai/gpt-oss-20b")

    def test_conserva_otras_opciones(self):
        self.config.write_text(json.dumps({"limite_tokens_sesion": 5000}), encoding="utf-8")
        c.modelo_usar("groq", "openai/gpt-oss-20b")
        datos = json.loads(self.config.read_text(encoding="utf-8"))
        self.assertEqual(datos["limite_tokens_sesion"], 5000)

    def test_aplicar_al_arrancar(self):
        self.config.write_text(json.dumps({"modelos": {"Groq": "qwen/qwen3.8-27b"}}), encoding="utf-8")
        c.aplicar_modelos_guardados()
        self.assertEqual(self.groq["modelo"], "qwen/qwen3.8-27b")

    def test_predeterminado(self):
        c.modelo_usar("groq", "openai/gpt-oss-20b")
        c.modelo_usar("groq", "predeterminado")
        self.assertEqual(self.groq["modelo"], c.MODELOS_PREDETERMINADOS["Groq"])
        datos = json.loads(self.config.read_text(encoding="utf-8"))
        self.assertNotIn("Groq", datos["modelos"])

    def test_proveedor_invalido(self):
        self.assertIn("no válido", c.modelo_usar("nada", "x"))

    def test_config_corrupta_no_rompe(self):
        self.config.write_text("{esto no es json", encoding="utf-8")
        c.aplicar_modelos_guardados()
        self.assertEqual(self.groq["modelo"], self.original)


if __name__ == "__main__":
    unittest.main()
