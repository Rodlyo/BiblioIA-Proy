"""
Pruebas del sensor IoT simulado (sensor_iot.py).

Ejecutar desde la carpeta del proyecto:  python -m unittest discover -s tests -v
"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sensor_iot as sensor  # noqa: E402  (importar no ejecuta el bucle del sensor)


class TestSensor(unittest.TestCase):
    def simular(self, lecturas, semilla=1):
        """Simula N lecturas como lo hace el sensor, recortando la lista igual que él."""
        random.seed(semilla)
        estado = {titulo: "Disponible" for titulo in sensor.LIBROS}
        prestatarios, eventos = {}, []
        for _ in range(lecturas):
            evento = sensor.generar_evento(estado, prestatarios)
            eventos = sensor.recortar_eventos(eventos + [evento])
        return estado, prestatarios, eventos

    def test_eventos_coherentes(self):
        """Nunca presta un libro ya prestado ni devuelve uno disponible."""
        random.seed(2)
        estado = {titulo: "Disponible" for titulo in sensor.LIBROS}
        prestatarios = {}
        for _ in range(3000):
            antes = dict(estado)
            evento = sensor.generar_evento(estado, prestatarios)
            if evento["accion"] == "prestamo":
                self.assertEqual(antes[evento["libro"]], "Disponible")
            else:
                self.assertEqual(antes[evento["libro"]], "Prestado")

    def test_devuelve_el_mismo_estudiante(self):
        random.seed(3)
        estado = {titulo: "Disponible" for titulo in sensor.LIBROS}
        prestatarios, quien = {}, {}
        for _ in range(2000):
            evento = sensor.generar_evento(estado, prestatarios)
            if evento["accion"] == "prestamo":
                quien[evento["libro"]] = evento["estudiante"]
            else:
                self.assertEqual(quien.pop(evento["libro"]), evento["estudiante"])

    def test_archivo_maximo_100_eventos(self):
        _, _, eventos = self.simular(1000)
        self.assertLessEqual(len(eventos), sensor.MAX_EVENTOS)

    def test_recorte_no_pierde_prestamos_abiertos(self):
        """Lo que se puede leer del archivo coincide con el estado real del sensor."""
        estado, prestatarios, eventos = self.simular(20000, semilla=7)
        reconstruido, quienes = sensor.reconstruir_estado(eventos)
        self.assertEqual(reconstruido, estado)
        self.assertEqual(quienes, prestatarios)

    def test_recorte_mantiene_orden(self):
        _, _, eventos = self.simular(500)
        fechas = [e["fecha"] for e in eventos]
        self.assertEqual(fechas, sorted(fechas))

    def test_formato_evento(self):
        random.seed(4)
        evento = sensor.generar_evento({t: "Disponible" for t in sensor.LIBROS}, {})
        self.assertEqual(set(evento), {"sensor", "libro", "accion", "estudiante", "fecha"})
        self.assertEqual(evento["sensor"], "RFID-01")


if __name__ == "__main__":
    unittest.main()
