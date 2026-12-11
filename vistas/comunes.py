"""
vistas/comunes.py - Piezas que usan varias pantallas: estado de la sesión,
barra lateral, encabezado y el chat con IA (lo usan el estudiante y el admin).
"""

from html import escape

import streamlit as st

from estilos import html, logo_svg
from ia import generate_response


# ===================== Estado de la sesión =====================
VALORES_INICIALES = {
    "pagina": "inicio",      # inicio | login | biblioteca
    "usuario": "",
    "rol": "",               # estudiante | admin
    "libro_activo": None,    # {"titulo": ..., "texto": ...}
    "mensajes": [],          # historial del chat
    "registro": [],          # preguntas hechas (para el reporte)
    "reporte": None,         # último reporte generado
    "mensajes_admin": [],    # historial del asistente IA del administrador
    "avisados": [],          # préstamos vencidos que el bot ya notificó
    "bitacora": [],          # avisos generados automáticamente por el bot
}


def iniciar_estado():
    """Crea en la sesión las claves que aún no existen (se llama en cada recarga)."""
    for clave, valor in VALORES_INICIALES.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor


def ir_a(pagina):
    """Cambia de pantalla y recarga la app."""
    st.session_state["pagina"] = pagina
    st.rerun()


def cerrar_sesion():
    """Limpia la sesión (usuario, rol, chats, alertas…) y vuelve al inicio."""
    for clave, valor in VALORES_INICIALES.items():
        st.session_state[clave] = [] if isinstance(valor, list) else valor
    ir_a("inicio")


# ===================== Elementos de las pantallas =====================
def barra_lateral():
    """Barra lateral: datos de la sesión (según el rol) y botón de cerrar sesión."""
    usuario = escape(st.session_state["usuario"])

    def dato(clave, valor):
        return f'<div class="dato-sesion"><div class="k">{clave}</div><div class="v">{valor}</div></div>'

    with st.sidebar:
        bloque = f'<div class="sidebar-marca">{logo_svg(46)}<span>BiblioIA</span></div>'
        bloque += dato("Usuario", usuario)
        if st.session_state["rol"] == "admin":
            bloque += dato("Rol", "Administrador")
            bloque += dato("Sensor conectado", "RFID-01")
        else:
            activo = st.session_state["libro_activo"]
            bloque += dato("Rol", "Estudiante")
            bloque += dato("Libro activo", f"{escape(activo['titulo']) if activo else 'Ninguno'}")
            bloque += dato("Preguntas realizadas", f"{len(st.session_state['registro'])}")
        html(bloque)

        st.divider()
        if st.button("Cerrar sesión", width="stretch"):
            cerrar_sesion()


def encabezado(etiqueta, descripcion):
    """Encabezado de los paneles: etiqueta del rol, saludo y una descripción."""
    html(
        '<div class="encabezado-pagina">'
        f'<span class="chip">{etiqueta}</span>'
        f'<div class="saludo">Hola, <span class="resaltado">{escape(st.session_state["usuario"])}</span></div>'
        f'<p>{descripcion}</p>'
        '</div>'
    )


def chat_ia(clave_historial, acciones, construir, texto_entrada, alto, max_tokens,
            al_preguntar=None):
    """
    Chat con IA reutilizable (lo usan el estudiante y el administrador):
    botones de acción rápida (2 por fila), historial con scroll, caja de texto
    y respuesta en streaming.

    - clave_historial: clave de st.session_state donde se guarda la conversación
    - acciones:        {texto del botón: prompt que se envía a la IA}
    - construir:       función que recibe el historial y devuelve los mensajes para la IA
    - al_preguntar:    función opcional que recibe cada pregunta (p. ej. para el reporte)
    """
    pendiente = None  # (texto que se muestra, prompt que se envía)
    etiquetas = list(acciones)
    # key="acciones_..." crea la clase CSS .st-key-acciones_... (texto sin mayúsculas)
    with st.container(key=f"acciones_{clave_historial}"):
        for inicio in range(0, len(etiquetas), 2):
            columnas = st.columns(2)
            for columna, etiqueta in zip(columnas, etiquetas[inicio:inicio + 2]):
                if columna.button(etiqueta, key=f"{clave_historial}_{etiqueta}", width="stretch"):
                    pendiente = (etiqueta, acciones[etiqueta])

    # Historial del chat dentro de un contenedor con scroll
    historial = st.session_state[clave_historial]
    caja_chat = st.container(height=alto)
    with caja_chat:
        for m in historial:
            with st.chat_message(m["role"]):
                st.markdown(m.get("mostrar", m["content"]))

    pregunta = st.chat_input(texto_entrada, key=f"entrada_{clave_historial}")
    if pregunta:
        pendiente = (pregunta, pregunta)

    # Si hay una nueva pregunta (escrita o de un botón), la enviamos a la IA
    if pendiente:
        mostrar, prompt = pendiente
        historial.append({"role": "user", "content": prompt, "mostrar": mostrar})
        if al_preguntar:
            al_preguntar(mostrar)
        with caja_chat:
            with st.chat_message("user"):
                st.markdown(mostrar)
            with st.chat_message("assistant"):
                respuesta = generate_response(construir(historial), st.empty(), max_tokens=max_tokens)
        historial.append({"role": "assistant", "content": respuesta})
