"""
vistas/estudiante.py - Panel del ESTUDIANTE: catálogo de cursos, chat con IA
sobre el libro activo (o su PDF) y el reporte automático de su sesión.
"""

from datetime import datetime
from html import escape

import streamlit as st

from automatizacion import armar_reporte, correo_configurado, enviar_correo
from catalogo import AREAS, LIBROS
from config import LIMITE_CARACTERES_PDF, MAX_TOKENS_RESPUESTA, leer_secreto
from estilos import html, titulo_seccion
from ia import ACCIONES_RAPIDAS, construir_mensajes, extraer_texto_pdf, resumir_consultas
from iot import cargar_eventos, estado_libros
from vistas.comunes import barra_lateral, chat_ia, encabezado


def activar_libro(titulo, texto):
    """Cambia el libro activo del chat y reinicia el historial de mensajes."""
    activo = st.session_state["libro_activo"]
    if activo is None or activo["titulo"] != titulo:
        st.session_state["libro_activo"] = {"titulo": titulo, "texto": texto}
        st.session_state["mensajes"] = []


def columna_libros(estado):
    """Columna izquierda: catálogo de libros y carga de PDF propio."""
    titulo_seccion("Catálogo de cursos", "Elige el libro de un curso para conversar sobre él "
                                         "con la IA. El estado lo informa el sensor RFID de la entrada.")
    activo = st.session_state["libro_activo"]

    # Filtros: por área y por texto (título, curso o autor)
    f1, f2 = st.columns([1, 1.3])
    area = f1.selectbox("Área", ["Todas las áreas"] + AREAS)
    busqueda = f2.text_input("Buscar", placeholder="Curso, título o autor").strip().lower()
    visibles = [
        (i, libro) for i, libro in enumerate(LIBROS)
        if (area == "Todas las áreas" or libro["area"] == area)
        and busqueda in f'{libro["titulo"]} {libro["curso"]} {libro["autor"]}'.lower()
    ]
    if not visibles:
        st.info("No hay libros que coincidan con la búsqueda.")

    # Cuadrícula de 2 columnas con una tarjeta por libro
    columnas = st.columns(2, gap="small")
    for posicion, (i, libro) in enumerate(visibles):
        situacion = estado[libro["titulo"]]
        clase_estado = "disponible" if situacion == "Disponible" else "prestado"
        es_activo = activo is not None and activo["titulo"] == libro["titulo"]
        with columnas[posicion % 2]:
            html(
                f'<div class="tarjeta{" activa" if es_activo else ""}">'
                f'<div class="curso-libro">{libro["curso"]}</div>'
                f'<div class="titulo-libro">{libro["titulo"]}</div>'
                f'<div class="meta">{libro["autor"]}</div>'
                f'<span class="estado {clase_estado}">{situacion}</span>'
                '</div>'
            )
            # El libro activo muestra su botón "relleno" y deshabilitado
            etiqueta = "En el chat" if es_activo else "Seleccionar"
            if st.button(etiqueta, key=f"sel_{i}", width="stretch", disabled=es_activo):
                activar_libro(libro["titulo"], libro["sinopsis"])
                st.rerun()
            st.write("")

    # --- Subir un PDF propio ---
    titulo_seccion("Sube tus apuntes o un capítulo",
                   "Archivo PDF con texto. La IA usa las primeras 2 o 3 páginas "
                   f"(hasta {LIMITE_CARACTERES_PDF:,} caracteres).")
    archivo = st.file_uploader("Selecciona un archivo PDF", type=["pdf"],
                               label_visibility="collapsed")
    if archivo is not None:
        try:
            texto = extraer_texto_pdf(archivo.getvalue())
        except Exception as e:
            st.error(f"No se pudo leer el PDF: {e}")
            return
        if not texto.strip():
            st.warning("El PDF no tiene texto extraíble (puede ser un documento escaneado).")
            return
        if len(texto) >= LIMITE_CARACTERES_PDF:
            st.caption(f"El PDF es largo: se usarán solo sus primeros {LIMITE_CARACTERES_PDF:,} "
                       "caracteres. Para otro tema, sube solo el capítulo que necesitas.")
        else:
            st.caption(f"Se extrajeron {len(texto):,} caracteres.")
        if st.button("Usar este PDF en el chat", type="primary"):
            activar_libro(f"PDF: {archivo.name}", texto)
            st.rerun()


def columna_chat(estado):
    """Columna derecha: chat con IA sobre el libro activo (conoce el estado del sensor)."""
    titulo_seccion("Chat con BiblioIA", "Responde solo con el contenido del libro activo.")
    libro = st.session_state["libro_activo"]

    if libro is None:
        st.info("Selecciona un libro del catálogo o sube un PDF para empezar a conversar.")
        st.chat_input("Primero selecciona un libro...", disabled=True)
        return

    html(f'<span class="pildora-libro">{escape(libro["titulo"])}</span>')

    # Integración con IoT: si el sensor dice que el libro está prestado, lo avisamos
    if estado.get(libro["titulo"]) == "Prestado":
        html(
            '<div class="aviso">Según el sensor RFID, este libro está <b>prestado</b> ahora. '
            'Puedes seguir consultándolo aquí, pedir libros disponibles similares con '
            '<b>Recomendar similar</b> o subir tu propio PDF.</div>'
        )

    def registrar(pregunta):
        """Cada pregunta queda registrada para el reporte automático."""
        st.session_state["registro"].append({
            "libro": libro["titulo"],
            "pregunta": pregunta,
            "hora": datetime.now().strftime("%H:%M:%S"),
        })

    chat_ia(
        clave_historial="mensajes",
        acciones=ACCIONES_RAPIDAS,
        construir=lambda historial: construir_mensajes(libro, historial, estado),
        texto_entrada="Escribe tu pregunta sobre el libro...",
        alto=450,
        max_tokens=MAX_TOKENS_RESPUESTA,
        al_preguntar=registrar,
    )


def pestana_reportes(eventos):
    """Automatización: genera un reporte con los datos de la sesión y del sensor."""
    titulo_seccion(
        "Reporte automático de la sesión",
        "Junta automáticamente tus consultas, el estado de préstamos del sensor IoT "
        "y un resumen generado por IA.",
    )

    if st.button("Generar reporte", type="primary"):
        registro = st.session_state["registro"]
        # Resumen de 3 líneas generado por la IA
        st.write("**Resumen de temas (IA):**")
        zona_resumen = st.empty()
        if registro:
            resumen = resumir_consultas(registro, zona_resumen)
        else:
            resumen = "No se realizaron consultas en esta sesión."
            zona_resumen.write(resumen)
        # Guardamos el reporte para que no se pierda al descargar o enviar
        st.session_state["reporte"] = armar_reporte(
            st.session_state["usuario"], registro, eventos, resumen
        )

    reporte = st.session_state["reporte"]
    if reporte is None:
        st.info("Presiona **Generar reporte** para crear el reporte de tu sesión.")
        return

    st.code(reporte["txt"], language=None)

    c1, c2 = st.columns(2)
    c1.download_button(
        "Descargar .txt", reporte["txt"].encode("utf-8"),
        file_name=f"reporte_biblioia_{reporte['fecha']}.txt", mime="text/plain",
    )
    c2.download_button(
        "Descargar .csv", reporte["csv"].encode("utf-8-sig"),  # utf-8-sig: tildes OK en Excel
        file_name=f"reporte_biblioia_{reporte['fecha']}.csv", mime="text/csv",
    )

    # --- Envío por correo: la sección solo aparece si hay datos SMTP en secrets.toml ---
    if not correo_configurado():
        return
    st.write("")
    titulo_seccion("Enviar por correo")
    destinatario = st.text_input("Correo del destinatario", value=leer_secreto("SMTP_USER"))
    if st.button("Enviar reporte", type="primary"):
        try:
            enviar_correo(destinatario, "Reporte BiblioIA", reporte["txt"], reporte["csv"])
            st.success(f"Reporte enviado a {destinatario}.")
        except Exception as e:
            st.error(f"No se pudo enviar el correo: {e}")


def pantalla_estudiante():
    """Panel del ESTUDIANTE: catálogo + chat con IA y su propio reporte."""
    barra_lateral()
    encabezado("Panel del estudiante",
               "Elige un libro, conversa con la IA y genera el reporte de tu sesión.")
    eventos = cargar_eventos()

    tab_biblio, tab_reportes = st.tabs(["Biblioteca", "Mi reporte"])
    with tab_biblio:
        estado = estado_libros(eventos)
        izquierda, derecha = st.columns([3, 2])
        with izquierda:
            columna_libros(estado)
        with derecha:
            columna_chat(estado)
    with tab_reportes:
        pestana_reportes(eventos)
