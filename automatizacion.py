"""
automatizacion.py - Eje de automatización (RPA).

- Bot de alertas: detecta solo los préstamos vencidos y genera recordatorios.
- Reporte automático: junta consultas, estado de préstamos y resumen de la IA (TXT y CSV).
- Envío del reporte por correo con smtplib (librería estándar).
"""

import csv
import io
import smtplib
from datetime import datetime
from email.message import EmailMessage

import streamlit as st

from catalogo import FORMATO_FECHA
from config import leer_secreto
from iot import estado_libros


def bot_alertas(vencidos):
    """
    Bot de automatización (RPA): se ejecuta solo en cada refresco del dashboard.
    Por cada préstamo vencido NUEVO genera un recordatorio de devolución,
    lo anota en la bitácora y muestra una notificación emergente.
    Cada préstamo se avisa una sola vez (se identifica por libro + fecha del préstamo).
    """
    for v in vencidos:
        clave = f'{v["libro"]}|{v["desde"]}'
        if clave in st.session_state["avisados"]:
            continue
        st.session_state["avisados"].append(clave)
        st.session_state["bitacora"].append({
            "Hora del aviso": datetime.now().strftime("%H:%M:%S"),
            "Libro": v["libro"],
            "Estudiante": v["estudiante"],
            "Prestado desde": v["desde"],
            "Acción del bot": f"Recordatorio de devolución generado para {v['estudiante']}",
        })
        st.toast(f"Préstamo vencido: {v['libro']} ({v['estudiante']})")


def armar_reporte(usuario, registro, eventos, resumen):
    """
    Arma el reporte de la sesión del estudiante en dos formatos (TXT y CSV) con:
    usuario, fecha, libros consultados, preguntas, estado de préstamos del sensor
    y el resumen escrito por la IA.
    """
    ahora = datetime.now().strftime(FORMATO_FECHA)
    libros_consultados = sorted({r["libro"] for r in registro})
    estado = estado_libros(eventos)

    # Texto del reporte (.txt)
    lineas = [
        "=" * 55,
        "REPORTE BiblioIA – Biblioteca Inteligente (UTP)",
        "=" * 55,
        f"Usuario: {usuario}",
        f"Fecha y hora: {ahora}",
        f"Libros consultados: {', '.join(libros_consultados) or 'Ninguno'}",
        f"Número de preguntas: {len(registro)}",
        "",
        "PREGUNTAS REALIZADAS:",
    ]
    lineas += [f"  {n}. [{r['hora']}] ({r['libro']}) {r['pregunta']}"
               for n, r in enumerate(registro, start=1)] or ["  (ninguna)"]
    lineas += ["", "ESTADO DE PRÉSTAMOS (sensor RFID-01):"]
    if eventos is None:
        lineas.append("  Sin datos: el sensor IoT no se ha ejecutado.")
    lineas += [f"  - {titulo}: {situacion}" for titulo, situacion in estado.items()]
    lineas += ["", "RESUMEN DE TEMAS (IA):", resumen]

    # Versión .csv (una fila por dato)
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow(["seccion", "libro", "detalle", "hora"])
    escritor.writerow(["usuario", "", usuario, ahora])
    for r in registro:
        escritor.writerow(["pregunta", r["libro"], r["pregunta"], r["hora"]])
    for titulo, situacion in estado.items():
        escritor.writerow(["prestamo", titulo, situacion, ahora])
    escritor.writerow(["resumen_ia", "", resumen.replace("\n", " "), ahora])

    return {
        "txt": "\n".join(lineas),
        "csv": salida.getvalue(),
        "fecha": datetime.now().strftime("%Y%m%d_%H%M%S"),
    }


def correo_configurado():
    """True si secrets.toml tiene los datos SMTP para enviar correos."""
    return bool(leer_secreto("SMTP_USER") and leer_secreto("SMTP_PASSWORD"))


def enviar_correo(destinatario, asunto, cuerpo, csv_texto):
    """Envía el reporte por correo usando smtplib (librería estándar de Python)."""
    usuario = leer_secreto("SMTP_USER")
    clave = leer_secreto("SMTP_PASSWORD")
    servidor = leer_secreto("SMTP_SERVER", "smtp.gmail.com")
    puerto = int(leer_secreto("SMTP_PORT", 587))

    mensaje = EmailMessage()
    mensaje["Subject"] = asunto
    mensaje["From"] = usuario
    mensaje["To"] = destinatario
    mensaje.set_content(cuerpo)
    mensaje.add_attachment(
        csv_texto.encode("utf-8"), maintype="text", subtype="csv",
        filename="reporte_biblioia.csv",
    )

    with smtplib.SMTP(servidor, puerto, timeout=20) as smtp:
        smtp.starttls()
        smtp.login(usuario, clave)
        smtp.send_message(mensaje)
