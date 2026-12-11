"""
vistas/admin.py - Panel del ADMINISTRADOR: dashboard IoT en tiempo real (con el
bot de alertas), estado del catálogo y asistente IA sobre los préstamos.
"""

from datetime import datetime
from html import escape

import altair as alt  # viene instalado junto con Streamlit (gráficos)
import pandas as pd  # viene instalado junto con Streamlit
import streamlit as st

from automatizacion import bot_alertas
from catalogo import LIBROS
from config import MAX_TOKENS_ADMIN, PLAZO_PRESTAMO_MIN, SEGUNDOS_REFRESCO
from estilos import VINO, html, titulo_seccion
from ia import SUGERENCIAS_ADMIN, mensajes_admin
from iot import cargar_eventos, detalle_libros, estado_libros, prestamos_vencidos
from vistas.comunes import barra_lateral, chat_ia, encabezado


# ===================== Monitoreo IoT =====================
def pestana_monitoreo():
    """IoT: muestra los datos recibidos del sensor RFID simulado."""
    c1, c2, c3 = st.columns([3, 1.4, 1], vertical_alignment="center")
    with c1:
        titulo_seccion("Monitoreo IoT", "Datos recibidos del sensor RFID simulado "
                                        "(RFID-01, entrada de la biblioteca).")
    automatico = c2.toggle(
        f"Auto ({SEGUNDOS_REFRESCO} s)", value=True,
        help="Actualiza el panel automáticamente con los nuevos eventos del sensor.",
    )
    if c3.button("Actualizar"):
        st.rerun()

    # st.fragment con run_every vuelve a ejecutar SOLO este panel cada N segundos,
    # sin recargar el resto de la página (el chat y el catálogo no se interrumpen).
    intervalo = SEGUNDOS_REFRESCO if automatico else None
    st.fragment(run_every=intervalo)(panel_monitoreo)(automatico)


def panel_monitoreo(automatico):
    """Contenido del dashboard IoT; se vuelve a leer eventos.json en cada refresco."""
    eventos = cargar_eventos()
    hora = datetime.now().strftime("%H:%M:%S")
    if automatico:
        html(f'<div class="en-vivo"><span class="punto"></span>EN VIVO · actualizado a las {hora}</div>')
    else:
        html(f'<div class="en-vivo pausa"><span class="punto"></span>EN PAUSA · actualizado a las {hora}</div>')
    st.write("")

    if eventos is None:
        st.warning("Aún no hay datos del sensor: no se encontró el archivo eventos.json.")
        st.write("Abre **otra terminal**, activa el entorno virtual y ejecuta el sensor:")
        st.code("python sensor_iot.py", language="bash")
        return

    estado = estado_libros(eventos)
    prestados = sum(1 for s in estado.values() if s == "Prestado")

    # Automatización: el bot revisa los préstamos vencidos en cada refresco
    vencidos = prestamos_vencidos(eventos)
    bot_alertas(vencidos)

    # Métricas principales
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Libros prestados", prestados)
    m2.metric("Libros disponibles", len(estado) - prestados)
    m3.metric("Préstamos vencidos", len(vencidos))
    m4.metric("Total de eventos", len(eventos))

    # Alerta destacada con los préstamos vencidos
    st.write("")
    if vencidos:
        cantidad = (f"{len(vencidos)} préstamo vencido" if len(vencidos) == 1
                    else f"{len(vencidos)} préstamos vencidos")
        items = "".join(
            f'<li><b>{v["libro"]}</b> · {escape(v["estudiante"])} · '
            f'prestado hace {v["minutos"]:.1f} min</li>'
            for v in vencidos
        )
        html(
            f'<div class="alerta"><div class="titulo-alerta">{cantidad}</div>'
            f'<div class="detalle-alerta">Plazo de la simulación: {PLAZO_PRESTAMO_MIN} minutos. '
            'El bot generó automáticamente un recordatorio de devolución para cada caso.</div>'
            f'<ul>{items}</ul></div>'
        )
    else:
        html('<div class="sin-alertas">Sin préstamos vencidos: todos los libros prestados '
             'están dentro del plazo.</div>')

    # Tabla con los últimos eventos (los más recientes primero)
    st.write("")
    titulo_seccion("Últimos eventos")
    if eventos:
        ultimos = list(reversed(eventos[-15:]))
        tabla = pd.DataFrame(ultimos)
        tabla = tabla.rename(columns={
            "sensor": "Sensor", "libro": "Libro", "accion": "Acción",
            "estudiante": "Estudiante", "fecha": "Fecha",
        })
        tabla["Acción"] = tabla["Acción"].map({"prestamo": "Préstamo", "devolucion": "Devolución"})
        # Altura suficiente para ver las 15 filas sin desplazarse dentro de la tabla
        st.dataframe(tabla, hide_index=True, width="stretch", height=35 * (len(ultimos) + 1) + 3)
    else:
        st.info("El archivo de eventos está vacío o se está escribiendo. Espera unos segundos.")

    # Gráfico de barras: número de préstamos por libro
    titulo_seccion(
        "Préstamos por libro",
        f"Cuántas veces se prestó cada libro en los {len(eventos)} eventos guardados por el sensor.",
    )
    conteo = {libro["titulo"]: 0 for libro in LIBROS}
    for e in eventos:
        if e.get("accion") == "prestamo" and e.get("libro") in conteo:
            conteo[e["libro"]] += 1
    st.altair_chart(grafico_prestamos(conteo), theme=None, width="stretch")

    # Bitácora del bot: evidencia de los avisos generados automáticamente
    titulo_seccion(
        "Bitácora del bot de alertas",
        "Avisos generados automáticamente en esta sesión, sin intervención del administrador.",
    )
    if st.session_state["bitacora"]:
        st.dataframe(pd.DataFrame(list(reversed(st.session_state["bitacora"]))),
                     hide_index=True, width="stretch")
    else:
        st.info("Aún no hay avisos. El bot revisa los préstamos cada "
                f"{SEGUNDOS_REFRESCO} segundos.")


def grafico_prestamos(conteo):
    """
    Gráfico de barras horizontal y minimalista (con Altair, incluido en Streamlit):
    - barras ordenadas de mayor a menor, en color vino;
    - el número de préstamos escrito al final de cada barra;
    - sin ejes, sin cuadrícula y sin bordes, solo los títulos de los libros.
    """
    datos = pd.DataFrame({"Libro": list(conteo), "Préstamos": list(conteo.values())})
    maximo = max(datos["Préstamos"].max(), 1)

    base = alt.Chart(datos).encode(
        y=alt.Y(
            "Libro:N", sort="-x", title=None,
            axis=alt.Axis(domain=False, ticks=False, labelLimit=420, labelPadding=12,
                          labelFontSize=13, labelColor="#1D1F20"),
        ),
        # Dejamos 15 % de espacio extra a la derecha para que quepa el número
        x=alt.X("Préstamos:Q", axis=None, scale=alt.Scale(domain=[0, maximo * 1.15])),
        tooltip=["Libro", "Préstamos"],
    )
    barras = base.mark_bar(color=VINO, cornerRadiusEnd=6, height=18)
    numeros = base.mark_text(
        align="left", dx=8, fontSize=14, fontWeight="bold", color="#1D1F20",
    ).encode(text="Préstamos:Q")

    return (
        (barras + numeros)
        .properties(height=alt.Step(34))
        .configure(font="Arial")
        .configure_view(stroke=None)
    )


# ===================== Estado del catálogo =====================
def panel_catalogo_admin():
    """Tabla con el estado de cada libro; se actualiza sola cada pocos segundos."""
    eventos = cargar_eventos()
    if eventos is None:
        st.warning("Aún no hay datos del sensor. Ejecuta en otra terminal: python sensor_iot.py")
    detalle = detalle_libros(eventos)
    vencidos = {v["libro"]: v for v in prestamos_vencidos(eventos)}

    def situacion(titulo):
        if titulo in vencidos:
            return f"Vencido ({vencidos[titulo]['minutos']:.1f} min)"
        return "En plazo" if detalle[titulo]["estado"] == "Prestado" else "—"

    filas = [
        {
            "Libro": libro["titulo"],
            "Autor": libro["autor"],
            "Curso": libro["curso"],
            "Estado": detalle[libro["titulo"]]["estado"],
            "Situación": situacion(libro["titulo"]),
            "En manos de": detalle[libro["titulo"]]["estudiante"],
            "Último movimiento": detalle[libro["titulo"]]["fecha"],
        }
        for libro in LIBROS
    ]
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch",
                 height=35 * (len(filas) + 1) + 3)
    st.caption(f"Actualizado a las {datetime.now().strftime('%H:%M:%S')}")


# ===================== Asistente IA =====================
def pestana_asistente_admin():
    """Asistente IA del administrador: preguntas en lenguaje natural sobre los préstamos."""
    titulo_seccion("Asistente IA",
                   "Pregunta en lenguaje natural sobre los préstamos. La IA responde solo "
                   "con los datos del sensor RFID.")
    # Los datos del sensor se leen en el momento de cada pregunta: la respuesta está al día
    chat_ia(
        clave_historial="mensajes_admin",
        acciones=SUGERENCIAS_ADMIN,
        construir=lambda historial: mensajes_admin(historial, cargar_eventos()),
        texto_entrada="Pregunta sobre los préstamos...",
        alto=420,
        max_tokens=MAX_TOKENS_ADMIN,
    )


def pantalla_admin():
    """Panel del ADMINISTRADOR: dashboard IoT, estado del catálogo y asistente IA."""
    barra_lateral()
    encabezado("Panel del administrador",
               "Supervisa en tiempo real los préstamos y devoluciones de la biblioteca.")

    tab_iot, tab_catalogo, tab_ia = st.tabs(["Monitoreo IoT", "Estado del catálogo", "Asistente IA"])
    with tab_iot:
        pestana_monitoreo()
    with tab_catalogo:
        titulo_seccion("Estado del catálogo",
                       "Quién tiene cada libro según las lecturas del sensor RFID-01.")
        st.fragment(run_every=SEGUNDOS_REFRESCO)(panel_catalogo_admin)()
    with tab_ia:
        pestana_asistente_admin()
