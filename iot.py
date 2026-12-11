"""
iot.py - Eje IoT: lee los eventos del sensor RFID (eventos.json) y los convierte
en información: estado de cada libro, quién lo tiene y préstamos vencidos.
"""

import json
import os
import time
from datetime import datetime

from catalogo import ARCHIVO_EVENTOS, FORMATO_FECHA, LIBROS
from config import PLAZO_PRESTAMO_MIN


def cargar_eventos():
    """Lee los eventos del sensor IoT. Devuelve None si el archivo no existe."""
    if not os.path.exists(ARCHIVO_EVENTOS):
        return None
    # Si el sensor está escribiendo justo en este momento, el archivo puede estar a medias:
    # esperamos un instante y reintentamos para no mostrar datos vacíos por error.
    for _ in range(10):
        try:
            with open(ARCHIVO_EVENTOS, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            time.sleep(0.05)
    return []


def detalle_libros(eventos):
    """
    Recorre los eventos del sensor y devuelve, por cada libro del catálogo:
    su estado (Disponible/Prestado), quién lo tiene y su último movimiento.
    """
    detalle = {
        libro["titulo"]: {"estado": "Disponible", "estudiante": "—", "fecha": "—"}
        for libro in LIBROS
    }
    for evento in eventos or []:
        info = detalle.get(evento.get("libro"))
        if info is None:
            continue
        prestado = evento.get("accion") == "prestamo"
        info["estado"] = "Prestado" if prestado else "Disponible"
        info["estudiante"] = evento.get("estudiante", "—") if prestado else "—"
        info["fecha"] = evento.get("fecha", "—")
    return detalle


def estado_libros(eventos):
    """Estado actual de cada libro: {título: "Disponible" | "Prestado"}."""
    return {titulo: info["estado"] for titulo, info in detalle_libros(eventos).items()}


def prestamos_vencidos(eventos):
    """Devuelve los libros prestados hace más de PLAZO_PRESTAMO_MIN minutos (más antiguos primero)."""
    ahora = datetime.now()
    vencidos = []
    for titulo, info in detalle_libros(eventos).items():
        if info["estado"] != "Prestado":
            continue
        try:
            desde = datetime.strptime(info["fecha"], FORMATO_FECHA)
        except ValueError:
            continue
        minutos = (ahora - desde).total_seconds() / 60
        if minutos > PLAZO_PRESTAMO_MIN:
            vencidos.append({"libro": titulo, "estudiante": info["estudiante"],
                             "desde": info["fecha"], "minutos": minutos})
    return sorted(vencidos, key=lambda v: v["minutos"], reverse=True)
