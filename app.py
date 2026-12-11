"""
app.py - BiblioIA: Biblioteca Inteligente
Proyecto final · Herramientas de Desarrollo Profesional TIC · UTP

Integra tres ejes:
  1. IoT simulado          -> iot.py (lee eventos.json que genera sensor_iot.py)
  2. IA generativa         -> ia.py (chat sobre los libros y asistente del admin, vía Groq)
  3. Automatización (RPA)  -> automatizacion.py (bot de alertas, reportes y correo)

Este archivo solo arranca la app y decide qué pantalla mostrar.
Ejecución:  streamlit run app.py
"""

import streamlit as st

from config import GROQ_API_KEY
from estilos import aplicar_estilos
from vistas.admin import pantalla_admin
from vistas.comunes import iniciar_estado, ir_a
from vistas.estudiante import pantalla_estudiante
from vistas.inicio import pantalla_inicio, pantalla_login

# 1. Configuración de la página (primera instrucción de Streamlit) y estilos
st.set_page_config(page_title="BiblioIA", page_icon="📚", layout="wide")
aplicar_estilos()

# 2. Sin clave de la IA no se puede continuar
if not GROQ_API_KEY:
    st.error(
        "No se encontró GROQ_API_KEY. Agrégala en el archivo "
        "`.streamlit/secrets.toml` y vuelve a cargar la página."
    )
    st.stop()

# 3. Memoria de la sesión (usuario, rol, chats, alertas…)
iniciar_estado()

# 4. Enrutador: muestra la pantalla según st.session_state["pagina"] y el rol
pagina = st.session_state["pagina"]
if pagina == "inicio":
    pantalla_inicio()
elif pagina == "login":
    pantalla_login()
elif pagina == "biblioteca" and st.session_state["usuario"]:
    if st.session_state["rol"] == "admin":
        pantalla_admin()        # administrador: dashboard, catálogo y asistente IA
    else:
        pantalla_estudiante()   # estudiante: catálogo + chat + reporte
else:
    ir_a("inicio")
