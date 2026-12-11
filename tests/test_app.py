"""
Pruebas de la aplicación web (app.py) con el probador oficial de Streamlit (AppTest).
No llaman a la IA: no gastan tokens de Groq.

Ejecutar desde la carpeta del proyecto:  python -m unittest discover -s tests -v
"""
import json
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta

from streamlit.testing.v1 import AppTest

PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(PROYECTO, "app.py")
FORMATO = "%Y-%m-%d %H:%M:%S"


def evento(libro, accion, estudiante, hace_segundos):
    fecha = (datetime.now() - timedelta(seconds=hace_segundos)).strftime(FORMATO)
    return {"sensor": "RFID-01", "libro": libro, "accion": accion,
            "estudiante": estudiante, "fecha": fecha}


# Química: prestada hace 5 min (VENCIDA) · Redes: prestada y devuelta · Cálculo: prestado hace 30 s
EVENTOS = [
    evento("Química", "prestamo", "Ana Torres", 300),
    evento("Redes de computadoras", "prestamo", "Luis Quispe", 240),
    evento("Redes de computadoras", "devolucion", "Luis Quispe", 180),
    evento("Cálculo de una variable", "prestamo", "María Huamán", 30),
]


class TestApp(unittest.TestCase):
    def setUp(self):
        # Cada prueba corre en una carpeta temporal con su propio eventos.json
        self.carpeta_original = os.getcwd()
        self.carpeta = tempfile.mkdtemp()
        os.chdir(self.carpeta)
        with open("eventos.json", "w", encoding="utf-8") as f:
            json.dump(EVENTOS, f, ensure_ascii=False)

    def tearDown(self):
        os.chdir(self.carpeta_original)
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def entrar(self, usuario=None, clave=None):
        at = AppTest.from_file(APP, default_timeout=30)
        at.secrets["GROQ_API_KEY"] = "clave-de-prueba"
        at.run()
        self.assertFalse(at.exception)
        if usuario is not None:
            at.button[0].click().run()          # "Ingresar"
            at.text_input[0].input(usuario)
            at.text_input[1].input(clave)
            at.button[0].click().run()          # "Entrar"
        return at

    def botones(self, at, texto):
        return [b for b in at.button if b.label == texto]

    # ---------------- Inicio y login ----------------
    def test_inicio(self):
        at = self.entrar()
        self.assertEqual(at.session_state["pagina"], "inicio")
        self.assertEqual([b.label for b in at.button], ["Ingresar"])

    def test_login_incorrecto(self):
        at = self.entrar("ana", "123")
        self.assertEqual(at.session_state["pagina"], "login")
        self.assertIn("incorrectos", at.error[0].value)

    # ---------------- Estudiante ----------------
    def test_estudiante_pestanas_y_catalogo(self):
        at = self.entrar("estudiante", "estudiante123")
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["rol"], "estudiante")
        self.assertEqual([t.label for t in at.tabs], ["Biblioteca", "Mi reporte"])
        self.assertEqual(len(self.botones(at, "Seleccionar")), 15)

    def test_estudiante_filtros(self):
        at = self.entrar("estudiante", "estudiante123")
        at.selectbox[0].select("Sistemas y Software").run()
        self.assertEqual(len(self.botones(at, "Seleccionar")), 5)
        at.selectbox[0].select("Todas las áreas").run()
        buscar = [t for t in at.text_input if t.label == "Buscar"][0]
        buscar.input("cálculo").run()
        self.assertEqual(len(self.botones(at, "Seleccionar")), 1)
        buscar.input("zzz").run()
        self.assertIn("No hay libros", at.info[0].value)

    def test_estudiante_libro_prestado_muestra_aviso(self):
        at = self.entrar("estudiante", "estudiante123")
        self.botones(at, "Seleccionar")[0].click().run()   # Química (prestada)
        self.assertEqual(at.session_state["libro_activo"]["titulo"], "Química")
        self.assertEqual(len(self.botones(at, "En el chat")), 1)
        self.assertTrue(any("prestado" in m.value and "aviso" in m.value for m in at.markdown))
        self.assertEqual(len(self.botones(at, "Resumir")), 1)

    def test_estudiante_reporte_sin_preguntas(self):
        at = self.entrar("estudiante", "estudiante123")
        self.botones(at, "Generar reporte")[0].click().run()
        reporte = at.session_state["reporte"]
        self.assertIn("Usuario: estudiante", reporte["txt"])
        self.assertIn("Número de preguntas: 0", reporte["txt"])
        self.assertIn("Química: Prestado", reporte["txt"])
        self.assertTrue(reporte["csv"].startswith("seccion,libro,detalle,hora"))

    # ---------------- Administrador ----------------
    def test_admin_dashboard_y_bot(self):
        at = self.entrar("admin", "admin123")
        self.assertFalse(at.exception)
        self.assertEqual([t.label for t in at.tabs],
                         ["Monitoreo IoT", "Estado del catálogo", "Asistente IA"])
        metricas = {m.label: m.value for m in at.metric}
        self.assertEqual(metricas, {"Libros prestados": "2", "Libros disponibles": "13",
                                    "Préstamos vencidos": "1", "Total de eventos": "4"})
        self.assertEqual(len(at.session_state["bitacora"]), 1)
        self.assertEqual(at.session_state["bitacora"][0]["Libro"], "Química")
        self.assertIn("Química", at.toast[0].value)
        at.run()  # otro refresco: el bot no debe repetir el aviso
        self.assertEqual(len(at.session_state["bitacora"]), 1)
        self.assertEqual(self.botones(at, "Seleccionar"), [])      # el admin no tiene chat de libros
        self.assertEqual(len(self.botones(at, "Resume la actividad reciente")), 1)

    def test_admin_estado_catalogo(self):
        at = self.entrar("admin", "admin123")
        tabla = [d.value for d in at.dataframe if "Situación" in d.value.columns][0]
        situacion = dict(zip(tabla["Libro"], tabla["Situación"]))
        self.assertTrue(situacion["Química"].startswith("Vencido"))
        self.assertEqual(situacion["Cálculo de una variable"], "En plazo")
        self.assertEqual(situacion["Redes de computadoras"], "—")

    def test_cerrar_sesion(self):
        at = self.entrar("admin", "admin123")
        self.botones(at, "Cerrar sesión")[0].click().run()
        self.assertEqual(at.session_state["pagina"], "inicio")
        self.assertEqual(at.session_state["rol"], "")
        self.assertEqual(at.session_state["bitacora"], [])

    def test_sin_sensor(self):
        os.remove("eventos.json")
        at = self.entrar("admin", "admin123")
        self.assertFalse(at.exception)
        self.assertTrue(any("python sensor_iot.py" in c.value for c in at.code))


if __name__ == "__main__":
    unittest.main()
