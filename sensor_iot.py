"""
sensor_iot.py - Sensor IoT simulado para BiblioIA.

Simula un lector RFID (ID "RFID-01") ubicado en la entrada de la biblioteca.
Cada 5 segundos "lee" la etiqueta RFID de un libro y registra si fue un
PRÉSTAMO o una DEVOLUCIÓN. Los eventos se guardan en eventos.json, que la
aplicación web (app.py) lee para mostrar el monitoreo en tiempo real.

Solo usa librerías estándar de Python: json, random, time, datetime, os
(y catalogo.py, que también es Python estándar).
Ejecución:  python sensor_iot.py      (detener con Ctrl+C)
"""

import json
import os
import random
import time
from datetime import datetime

# Títulos, nombre del archivo y formato de fecha: los mismos que usa la app
from catalogo import ARCHIVO_EVENTOS, FORMATO_FECHA, TITULOS

# --- Configuración del sensor ---
SENSOR_ID = "RFID-01"
INTERVALO_SEGUNDOS = 5
MAX_EVENTOS = 100  # solo se guardan los últimos 100 eventos

# Libros que el lector RFID puede detectar (vienen de catalogo.py)
LIBROS = TITULOS

# Nombres aleatorios de estudiantes para simular quién pasa por el lector
ESTUDIANTES = [
    "Ana Torres", "Luis Quispe", "María Huamán", "Carlos Rojas",
    "Lucía Fernández", "Jorge Mamani", "Valeria Castillo", "Diego Flores",
    "Camila Paredes", "Andrés Salazar",
]


def cargar_eventos():
    """Lee eventos.json si existe; si no existe o está dañado, devuelve una lista vacía."""
    if not os.path.exists(ARCHIVO_EVENTOS):
        return []
    try:
        with open(ARCHIVO_EVENTOS, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def recortar_eventos(eventos):
    """
    Deja como máximo MAX_EVENTOS eventos, pero NUNCA borra el préstamo de un libro
    que sigue prestado. Si lo borráramos, la app creería que el libro está disponible
    (y justo los préstamos más largos, los vencidos, desaparecerían de las alertas).
    Se conservan esos préstamos abiertos + los eventos más recientes, en orden.
    """
    if len(eventos) <= MAX_EVENTOS:
        return eventos
    # Último evento de cada libro del catálogo
    ultimo = {}
    for i, evento in enumerate(eventos):
        if evento.get("libro") in LIBROS:
            ultimo[evento["libro"]] = i
    # Si ese último evento es un préstamo, el libro sigue prestado: se conserva
    abiertos = {i for i in ultimo.values() if eventos[i].get("accion") == "prestamo"}
    resto = [i for i in range(len(eventos)) if i not in abiertos]
    espacio = MAX_EVENTOS - len(abiertos)
    conservar = abiertos | set(resto[max(len(resto) - espacio, 0):])
    return [evento for i, evento in enumerate(eventos) if i in conservar]


def guardar_eventos(eventos):
    """Guarda en eventos.json como máximo MAX_EVENTOS eventos (ver recortar_eventos)."""
    with open(ARCHIVO_EVENTOS, "w", encoding="utf-8") as f:
        json.dump(recortar_eventos(eventos), f, ensure_ascii=False, indent=2)


def reconstruir_estado(eventos):
    """
    Reconstruye el estado de cada libro a partir de los eventos ya guardados,
    para que el sensor continúe de forma coherente si se reinicia.
    Devuelve:
      - estado:       {libro: "Disponible" | "Prestado"}
      - prestatarios: {libro: nombre del estudiante que lo tiene}
    """
    estado = {libro: "Disponible" for libro in LIBROS}
    prestatarios = {}
    for evento in eventos:
        libro = evento.get("libro")
        if libro not in estado:
            continue
        if evento.get("accion") == "prestamo":
            estado[libro] = "Prestado"
            prestatarios[libro] = evento.get("estudiante")
        elif evento.get("accion") == "devolucion":
            estado[libro] = "Disponible"
            prestatarios.pop(libro, None)
    return estado, prestatarios


def generar_evento(estado, prestatarios):
    """
    Simula una lectura RFID coherente con el estado actual:
      - Si el libro está Disponible  -> solo puede ser un PRÉSTAMO.
      - Si el libro está Prestado    -> solo puede ser una DEVOLUCIÓN
        (y la hace el mismo estudiante que se lo llevó).
    """
    libro = random.choice(LIBROS)

    if estado[libro] == "Disponible":
        accion = "prestamo"
        estudiante = random.choice(ESTUDIANTES)
        estado[libro] = "Prestado"
        prestatarios[libro] = estudiante
    else:
        accion = "devolucion"
        estudiante = prestatarios.pop(libro, random.choice(ESTUDIANTES))
        estado[libro] = "Disponible"

    return {
        "sensor": SENSOR_ID,
        "libro": libro,
        "accion": accion,
        "estudiante": estudiante,
        "fecha": datetime.now().strftime(FORMATO_FECHA),
    }


def main():
    eventos = cargar_eventos()
    estado, prestatarios = reconstruir_estado(eventos)

    print("=" * 60)
    print(f"  Sensor {SENSOR_ID} iniciado - Entrada de la biblioteca BiblioIA")
    print(f"  Generando una lectura cada {INTERVALO_SEGUNDOS} segundos.")
    print(f"  Los eventos se guardan en: {os.path.abspath(ARCHIVO_EVENTOS)}")
    print("  Presiona Ctrl+C para detener el sensor.")
    print("=" * 60)

    try:
        while True:
            evento = generar_evento(estado, prestatarios)
            eventos.append(evento)
            eventos = recortar_eventos(eventos)  # lista acotada sin perder préstamos abiertos
            guardar_eventos(eventos)

            # Mostramos la lectura en la terminal
            simbolo = "PRÉSTAMO  " if evento["accion"] == "prestamo" else "DEVOLUCIÓN"
            print(f"[{evento['fecha']}] {SENSOR_ID} | {simbolo} | "
                  f"{evento['libro']} | {evento['estudiante']}", flush=True)

            time.sleep(INTERVALO_SEGUNDOS)
    except KeyboardInterrupt:
        print("\nSensor RFID-01 detenido por el usuario. ¡Hasta luego!")


if __name__ == "__main__":
    main()
