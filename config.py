"""
config.py - Configuración de BiblioIA: claves (secrets.toml), cuentas de usuario
y todas las constantes que ajustan el comportamiento de la app.
"""

import streamlit as st


def leer_secreto(nombre, defecto=None):
    """Lee un valor de .streamlit/secrets.toml sin fallar si el archivo no existe."""
    try:
        return st.secrets.get(nombre, defecto)
    except Exception:
        return defecto


# ---------------- IA (Groq) ----------------
GROQ_API_KEY = leer_secreto("GROQ_API_KEY")
MODELO = "openai/gpt-oss-120b"


# Máximo de tokens por respuesta (incluye el "razonamiento" interno del modelo).
# Groq descuenta este máximo del límite gratuito de 8 000 tokens/minuto ANTES de responder;
# sin indicarlo reserva unos 3 000 por pregunta y solo caben 2 o 3 preguntas por minuto.
MAX_TOKENS_RESPUESTA = 1500
MAX_TOKENS_ADMIN = 1000    # respuestas del asistente del administrador
MAX_TOKENS_RESUMEN = 500   # resumen de 3 líneas del reporte


# Cuántos mensajes previos del chat se envían a la IA. El plan gratuito de Groq permite
# 8 000 tokens por minuto: enviar todo el historial agotaría ese límite en 1 o 2 preguntas.
HISTORIAL_MAX = 6


# Texto máximo que se toma de un PDF (unas 2-3 páginas, ~1 700 tokens). Con más texto,
# cada pregunta gastaría gran parte del límite gratuito de Groq (8 000 tokens/minuto).
LIMITE_CARACTERES_PDF = 6000


# ---------------- Login simulado ----------------
# Cuentas del login simulado (sin base de datos). Cada usuario tiene un ROL:
#   - estudiante: ve el catálogo, conversa con la IA y genera su reporte.
#   - admin:      ve el dashboard IoT y el estado del catálogo (sin chat).
# Se pueden cambiar en secrets.toml; si no están, se usan estos valores de prueba.
CUENTAS = {
    leer_secreto("ESTUDIANTE_USER", "estudiante"): (
        leer_secreto("ESTUDIANTE_PASSWORD", "estudiante123"), "estudiante"
    ),
    leer_secreto("ADMIN_USER", "admin"): (
        leer_secreto("ADMIN_PASSWORD", "admin123"), "admin"
    ),
}


# ---------------- IoT ----------------
# Plazo de préstamo de la simulación: el sensor genera un evento cada 5 s,
# así que usamos minutos en lugar de días para que la demo muestre vencimientos.
PLAZO_PRESTAMO_MIN = 2


# El sensor genera un evento cada 5 s. Si el dashboard también se refrescara cada 5 s,
# podría quedar desfasado y mostrar siempre la lectura anterior (casi 5 s de retraso).
# Refrescando cada 2 s, cada lectura nueva aparece en pantalla en 2 s como máximo.
SEGUNDOS_REFRESCO = 2
