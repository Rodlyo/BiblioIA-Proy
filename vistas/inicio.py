"""
vistas/inicio.py - Pantalla de inicio (portada) y login simulado.
"""

import streamlit as st

from config import CUENTAS
from estilos import html, icono_svg, logo_svg
from vistas.comunes import ir_a


def pantalla_inicio():
    # Las tres funciones principales (los tres ejes del proyecto)
    funciones = [
        ("chat", "Chat con IA",
         "Pregunta, resume y repasa cualquier libro del catálogo o tu propio PDF, "
         "con respuestas basadas solo en su contenido."),
        ("reporte", "Reportes automáticos",
         "Genera un reporte de tus consultas con resumen hecho por IA, "
         "descárgalo en TXT/CSV o envíalo por correo."),
        ("iot", "Monitoreo IoT",
         "Visualiza en tiempo real los préstamos y devoluciones registrados "
         "por el lector RFID de la entrada."),
    ]
    franja = "".join(
        f'<div class="funcion"><div class="circulo">{icono_svg(icono)}</div>'
        f'<div class="nombre">{titulo}</div><p>{texto}</p></div>'
        for icono, titulo, texto in funciones
    )

    # Portada oscura (a todo el ancho): logo grande, nombre, titular con
    # palabra resaltada y etiquetas; debajo, la franja con las 3 funciones.
    html(
        '<div class="hero">'
        f'{logo_svg(150)}'
        '<div class="marca"><span class="chip">BiblioIA · Biblioteca Inteligente</span></div>'
        '<div class="flecha"></div>'
        '<div class="titular">Lee, pregunta<br>y aprende<br><span class="resaltado">con IA</span></div>'
        '<div class="frase">Tu biblioteca ahora conversa contigo.</div>'
        '<div class="chips"><span class="chip">Proyecto final</span><span class="chip-flecha">→</span>'
        '<span class="chip">Herramientas de Desarrollo Profesional TIC · UTP</span></div>'
        '</div>'
        '<div class="franja"><div class="encabezado-franja">Conoce lo que puedes hacer</div>'
        f'{franja}</div>'
    )

    # ¿Qué es BiblioIA?
    html(
        '<div class="seccion-centro">'
        '<div class="etiqueta">¿Qué es?</div>'
        '<div class="titulo">Una biblioteca que <span class="resaltado">te entiende</span></div>'
        '<p><b>BiblioIA</b> es la biblioteca inteligente de los cursos de la universidad: química, cálculo, física, programación, redes, economía y más. Permite conversar '
        'con una IA sobre el contenido de un libro, genera reportes automáticos de tus '
        'consultas y monitorea los préstamos de la biblioteca mediante un sensor RFID simulado.</p>'
        '</div>'
    )

    # Botón "Ingresar" centrado
    _, medio, _ = st.columns([2, 1, 2])
    if medio.button("Ingresar", type="primary", width="stretch"):
        ir_a("login")

    html('<div class="pie">BiblioIA · Universidad Tecnológica del Perú · 2026</div>')


def pantalla_login():
    _, centro, _ = st.columns([1, 1.1, 1])
    with centro:
        html(
            '<div class="login-cabecera">'
            f'{logo_svg(96)}'
            '<div class="titulo">Bienvenido a<br><span class="resaltado">BiblioIA</span></div>'
            '<p>Ingresa para explorar el catálogo y conversar con la IA.</p>'
            '</div>'
        )
        with st.form("form_login"):
            usuario = st.text_input("Usuario", placeholder="estudiante o admin")
            contrasena = st.text_input("Contraseña", type="password", placeholder="••••••••")
            entrar = st.form_submit_button("Entrar", type="primary", width="stretch")

        if entrar:
            # Buscamos el usuario en CUENTAS y comprobamos su contraseña
            cuenta = CUENTAS.get(usuario.strip())
            if cuenta and contrasena == cuenta[0]:
                st.session_state["usuario"] = usuario.strip()
                st.session_state["rol"] = cuenta[1]  # el rol decide qué panel se muestra
                ir_a("biblioteca")
            else:
                st.error("Usuario o contraseña incorrectos.")

        html(
            '<div class="nota">Cuentas de prueba: <b>estudiante</b> / estudiante123 · '
            '<b>admin</b> / admin123</div>'
        )
        _, medio, _ = st.columns([1, 1.4, 1])
        if medio.button("← Volver al inicio", type="tertiary", width="stretch"):
            ir_a("inicio")
