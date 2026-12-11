"""
ia.py - Eje de IA generativa y prompt engineering.

Conexión con Groq (librería openai), los prompts del sistema, las acciones rápidas
y el armado de los mensajes que se envían al modelo (libro + datos del sensor).
"""

import io
from datetime import datetime

import streamlit as st
from openai import APIStatusError, OpenAI, RateLimitError
from pypdf import PdfReader

from catalogo import FORMATO_FECHA, LIBROS
from config import (GROQ_API_KEY, HISTORIAL_MAX, LIMITE_CARACTERES_PDF, MAX_TOKENS_RESPUESTA,
                    MAX_TOKENS_RESUMEN, MODELO, PLAZO_PRESTAMO_MIN)
from iot import detalle_libros, prestamos_vencidos


@st.cache_resource
def obtener_cliente():
    """Cliente de la API de Groq (compatible con la librería openai). Se crea una sola vez."""
    return OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_API_KEY)


def generate_response(messages, placeholder, max_tokens=MAX_TOKENS_RESPUESTA):
    """
    Envía los mensajes al modelo y muestra la respuesta en streaming
    (palabra por palabra) dentro del placeholder, con el cursor "▌".
    Devuelve el texto completo de la respuesta.
    """
    respuesta = ""
    motivo_fin = None
    # Mensaje inmediato: el modelo "piensa" unos segundos antes de escribir
    placeholder.markdown("_Analizando…_ ▌")
    try:
        stream = obtener_cliente().chat.completions.create(
            model=MODELO,
            messages=messages,
            temperature=0.7,
            stream=True,
            max_tokens=max_tokens,
        )
        for chunk in stream:
            if not chunk.choices:
                continue
            motivo_fin = chunk.choices[0].finish_reason or motivo_fin
            if chunk.choices[0].delta.content:
                respuesta += chunk.choices[0].delta.content
                placeholder.markdown(respuesta + "▌")
        if motivo_fin == "length":
            respuesta += "\n\n_(Respuesta recortada por longitud. Pide que continúe o sé más específico.)_"
        placeholder.markdown(respuesta)
    except (RateLimitError, APIStatusError) as e:
        if isinstance(e, RateLimitError) or e.status_code == 413:
            # Plan gratuito de Groq: máximo 8 000 tokens por minuto para este modelo
            respuesta = ("La IA alcanzó el límite gratuito de Groq (tokens por minuto). "
                         "Espera unos segundos y vuelve a intentarlo.")
        else:
            respuesta = f"Ocurrió un error al contactar con la IA: {e}"
        placeholder.error(respuesta)
    except Exception as e:
        respuesta = f"Ocurrió un error al contactar con la IA: {e}"
        placeholder.error(respuesta)
    return respuesta


# ===================== Prompts =====================
# Prompt de sistema: define el rol, el tono y las reglas del asistente
SYSTEM_PROMPT = (
    "Eres BiblioIA, asistente de biblioteca de la UTP. Respondes en español, de forma "
    "clara y amable, adaptada a estudiantes. Usa ÚNICAMENTE el contenido del libro activo "
    "que se te proporciona. Si la respuesta no está en el libro, dilo claramente y no "
    "inventes. Cuando sea posible, indica la parte o capítulo de donde sacas la información."
)


# Acciones rápidas: cada botón tiene su propio prompt especializado
ACCIONES_RAPIDAS = {
    "Resumir": (
        "Haz un resumen del libro activo en exactamente 5 puntos clave, numerados, "
        "cada uno en una o dos oraciones."
    ),
    "Explicar fácil": (
        "Explica de qué trata el libro activo como si se lo contaras a un niño de 10 años: "
        "usa palabras sencillas, frases cortas y algún ejemplo cotidiano."
    ),
    "Preguntas de repaso": (
        "Crea 5 preguntas de opción múltiple (a, b, c, d) sobre el contenido del libro activo. "
        "No marques la respuesta en cada pregunta; coloca todas las respuestas correctas "
        "juntas al final, bajo el título 'Respuestas'."
    ),
    # Integración IA + IoT: solo recomienda libros que el sensor marca como disponibles
    "Recomendar similar": (
        "Recomienda hasta 3 libros del catálogo de BiblioIA que se relacionen con el libro "
        "activo o lo complementen, elegidos ÚNICAMENTE de la lista de libros DISPONIBLES ahora "
        "según el sensor RFID. Para cada uno indica su curso y explica en una o dos oraciones "
        "por qué le sirve al estudiante. Si ningún libro disponible se relaciona bien, dilo y "
        "sugiere el más cercano. No recomiendes libros que no estén en esa lista."
    ),
}


# Prompt de sistema del ASISTENTE DEL ADMINISTRADOR (responde con datos del sensor)
SYSTEM_PROMPT_ADMIN = (
    "Eres el asistente de datos de BiblioIA para el administrador de la biblioteca de la UTP. "
    "Respondes en español, de forma breve, clara y ordenada (usa listas o tablas cortas cuando "
    "ayuden). Usa ÚNICAMENTE los datos del sensor RFID que se te proporcionan; no inventes "
    "cifras, nombres ni fechas. Cuando des números, indica de dónde salen (por ejemplo, 'en los "
    "últimos 100 eventos'). Si la pregunta no se puede responder con esos datos, dilo claramente."
)


# Preguntas sugeridas para el asistente del administrador.
# El botón muestra el texto corto; a la IA se le envía un prompt preciso (formato y extensión).
SUGERENCIAS_ADMIN = {
    "¿Qué curso se presta más?": (
        "¿Qué curso se presta más? Responde con una tabla corta de los 3 cursos con más "
        "préstamos (curso y número de préstamos) y una oración de conclusión."
    ),
    "¿Quién tiene libros ahora mismo?": (
        "¿Quién tiene libros prestados ahora mismo? Responde con una tabla corta: estudiante, "
        "libro, curso y desde qué hora. Marca los préstamos vencidos. Si no hay ninguno, dilo."
    ),
    "¿Hay préstamos vencidos?": (
        "¿Hay préstamos vencidos? Si los hay, lista libro, estudiante y minutos de préstamo, y "
        "sugiere una acción breve para el administrador. Si no hay, dilo en una oración."
    ),
    "Resume la actividad reciente": (
        "Resume la actividad reciente de la biblioteca en máximo 5 viñetas breves: cantidad de "
        "préstamos y devoluciones, cursos y libros más movidos, estudiantes más activos y "
        "préstamos vencidos. No copies la lista de eventos."
    ),
}


# ===================== Contexto para el estudiante =====================
@st.cache_data(show_spinner=False)
def extraer_texto_pdf(contenido_bytes):
    """Extrae el texto de un PDF (marcando cada página) y lo limita a LIMITE_CARACTERES_PDF."""
    lector = PdfReader(io.BytesIO(contenido_bytes))
    partes = []
    for numero, pagina in enumerate(lector.pages, start=1):
        texto = pagina.extract_text() or ""
        if texto.strip():
            partes.append(f"--- Página {numero} ---\n{texto}")
    return "\n".join(partes)[:LIMITE_CARACTERES_PDF]


def contexto_sensor_estudiante(estado, titulo_activo):
    """
    Integración IA + IoT: le cuenta a la IA qué dice el sensor RFID en este momento
    (si el libro activo está prestado y qué libros del catálogo están disponibles).
    """
    if titulo_activo in estado:
        situacion = f"El libro activo está {estado[titulo_activo].upper()} en este momento."
    else:
        situacion = "El libro activo es un PDF subido por el estudiante (no está en el catálogo físico)."
    disponibles = [
        f"- {l['titulo']} (curso: {l['curso']}; autor: {l['autor']})"
        for l in LIBROS
        if estado[l["titulo"]] == "Disponible" and l["titulo"] != titulo_activo
    ]
    return (
        "Datos en tiempo real del sensor RFID-01 de la biblioteca:\n"
        f"{situacion}\n"
        "Libros del catálogo DISPONIBLES ahora:\n"
        + ("\n".join(disponibles) if disponibles else "- (ninguno)")
        + "\nUsa estos datos solo si el estudiante pregunta por disponibilidad o pide recomendaciones."
    )


def recortar_historial(historial):
    """Solo los últimos HISTORIAL_MAX mensajes, con role y content (sin el texto corto del botón)."""
    return [{"role": m["role"], "content": m["content"]} for m in historial[-HISTORIAL_MAX:]]


def construir_mensajes(libro, historial, estado):
    """Mensajes para la IA del estudiante: reglas + libro activo + datos del sensor + historial."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "system",
            "content": f"Contenido del libro activo «{libro['titulo']}»:\n\n{libro['texto']}",
        },
        {"role": "system", "content": contexto_sensor_estudiante(estado, libro["titulo"])},
    ] + recortar_historial(historial)


def resumir_consultas(registro, placeholder):
    """Pide a la IA un resumen de 3 líneas de los temas que consultó el estudiante."""
    lista = "\n".join(f"- ({r['libro']}) {r['pregunta']}" for r in registro)
    return generate_response(
        [
            {"role": "system", "content": "Eres BiblioIA, asistente de biblioteca de la UTP. Respondes en español."},
            {"role": "user", "content": (
                "Resume en exactamente 3 líneas breves los temas que consultó el "
                f"estudiante, a partir de esta lista de preguntas:\n{lista}"
            )},
        ],
        placeholder,
        max_tokens=MAX_TOKENS_RESUMEN,
    )


# ===================== Contexto para el administrador =====================
def contexto_admin(eventos):
    """
    Resume los datos del sensor en texto COMPACTO para que la IA del administrador
    responda con datos reales. Se envían resúmenes (no los 100 eventos completos)
    para no superar el límite gratuito de Groq de 8 000 tokens por minuto.
    """
    if not eventos:
        return "No hay datos del sensor RFID todavía (eventos.json no existe o está vacío)."

    detalle = detalle_libros(eventos)
    curso_de = {l["titulo"]: l["curso"] for l in LIBROS}
    area_de = {l["titulo"]: l["area"] for l in LIBROS}
    validos = [e for e in eventos if e.get("libro") in curso_de]
    prestamos = [e for e in validos if e.get("accion") == "prestamo"]

    lineas = [
        f"Fecha y hora actual: {datetime.now().strftime(FORMATO_FECHA)}",
        f"Plazo de préstamo de la simulación: {PLAZO_PRESTAMO_MIN} minutos.",
        f"Eventos guardados por el sensor RFID-01: {len(validos)} "
        f"(desde {validos[0]['fecha'] if validos else '—'} hasta "
        f"{validos[-1]['fecha'] if validos else '—'}): {len(prestamos)} préstamos y "
        f"{len(validos) - len(prestamos)} devoluciones.",
        "",
        "ESTADO ACTUAL POR LIBRO (libro | curso | área | estado | en manos de | último movimiento):",
    ]
    for titulo, info in detalle.items():
        lineas.append(f"- {titulo} | {curso_de[titulo]} | {area_de[titulo]} | {info['estado']} | "
                      f"{info['estudiante']} | {info['fecha']}")

    vencidos = prestamos_vencidos(eventos)
    lineas += ["", "PRÉSTAMOS VENCIDOS:"]
    lineas += [f"- {v['libro']} | {v['estudiante']} | prestado desde {v['desde']} "
               f"({v['minutos']:.1f} min)" for v in vencidos] or ["- (ninguno)"]

    # Conteos de préstamos por curso, por área y por estudiante (de mayor a menor)
    agrupaciones = [
        ("CURSO", lambda e: curso_de[e["libro"]]),
        ("ÁREA", lambda e: area_de[e["libro"]]),
        ("ESTUDIANTE", lambda e: e.get("estudiante", "—")),
    ]
    for nombre, clave in agrupaciones:
        conteo = {}
        for e in prestamos:
            conteo[clave(e)] = conteo.get(clave(e), 0) + 1
        lineas += ["", f"PRÉSTAMOS POR {nombre} (en estos eventos):"]
        lineas += [f"- {k}: {n}" for k, n in sorted(conteo.items(), key=lambda x: -x[1])]

    # Solo los 15 eventos más recientes (el resto ya está resumido arriba)
    lineas += ["", "ÚLTIMOS 15 EVENTOS (fecha | acción | libro | estudiante):"]
    lineas += [f"- {e.get('fecha')} | {e.get('accion')} | {e.get('libro')} | {e.get('estudiante')}"
               for e in validos[-15:]]
    return "\n".join(lineas)


def mensajes_admin(historial, eventos):
    """Mensajes para el asistente del administrador: reglas + datos del sensor + historial."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT_ADMIN},
        {"role": "system", "content": contexto_admin(eventos)},
    ] + recortar_historial(historial)
