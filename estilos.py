"""
estilos.py - Identidad visual de BiblioIA (inspirada en la web de la UTP).

Paleta: Vino #7A0319 · Negro #000000 · Grafito #1D1F20 · Gris #F4F4F4 · Blanco #FFFFFF
Fuente: Arial. Aquí están el CSS, el logo (SVG propio) y pequeñas ayudas visuales.
"""

import streamlit as st

VINO = "#7A0319"


# Hoja de estilos de toda la app
CSS = """
<style>
/* Variables de color y fuentes: se cambian aquí y se aplican en toda la página */
:root {
    --vino: #7A0319;
    --negro: #000000;
    --grafito: #1D1F20;
    --gris: #F4F4F4;
    --blanco: #FFFFFF;
    --vino-suave: rgba(122, 3, 25, 0.07);
    --sombra: 0 4px 18px rgba(0, 0, 0, 0.07);
    --fuente: Arial, Helvetica, sans-serif;
    --fuente-titulo: "Arial Black", Arial, Helvetica, sans-serif;
    /* Flecha diagonal (↘) dibujada en SVG, usada como acento en los títulos */
    --flecha-vino: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M5 5L18 18M18 7V18H7' stroke='%237A0319' stroke-width='4' fill='none'/%3E%3C/svg%3E");
    --flecha-blanca: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M5 5L18 18M18 7V18H7' stroke='%23FFFFFF' stroke-width='4' fill='none'/%3E%3C/svg%3E");
    /* Fondo oscuro con brillo vino y líneas diagonales sutiles */
    --fondo-oscuro:
        radial-gradient(circle at 85% 15%, rgba(122, 3, 25, 0.65), transparent 45%),
        radial-gradient(circle at 8% 95%, rgba(122, 3, 25, 0.40), transparent 40%),
        repeating-linear-gradient(135deg, rgba(255, 255, 255, 0.035) 0 2px, transparent 2px 22px);
}

/* ---------- Tipografía: Arial en toda la página ---------- */
html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp input,
.stApp textarea, .stApp button, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    font-family: var(--fuente) !important;
}
h1, h2, h3 { color: var(--grafito); }
.block-container { padding-top: 4.6rem; }
/* En el inicio la portada se pega a la barra superior */
/* y el pie de página queda pegado al final (sin el margen inferior de Streamlit) */
.stApp:has(.hero) .block-container { padding-top: 2.75rem; padding-bottom: 0; }

/* ---------- Barra superior negra con el bloque de marca a la izquierda ---------- */
header[data-testid="stHeader"] { background-color: var(--negro); }
header[data-testid="stHeader"]::before {
    content: "BIBLIOIA · UTP";
    position: absolute;
    top: 0; bottom: 0; left: 0;
    display: flex;
    align-items: center;
    padding: 0 1.6rem;
    background-color: var(--grafito);
    border-left: 6px solid var(--vino);
    color: var(--blanco);
    font-family: var(--fuente-titulo);
    font-size: 1rem;
    letter-spacing: 1px;
}
header[data-testid="stHeader"] button,
header[data-testid="stHeader"] svg { color: var(--blanco); }
/* Ocultamos el botón "Deploy" y el menú de opciones de Streamlit */
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"] { display: none !important; }

/* ---------- Botones: rectos, en mayúsculas y en negrita ---------- */
[data-testid^="stBaseButton"] p {
    color: inherit;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    font-size: 0.9rem;
}
/* Primario: fondo vino; al pasar el mouse cambia a negro */
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"] {
    background-color: var(--vino);
    color: var(--blanco);
    border: 1px solid var(--vino);
    border-radius: 4px;
    padding: 0.6rem 1.4rem;
    transition: background-color 0.2s;
}
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background-color: var(--negro);
    border-color: var(--negro);
    color: var(--blanco);
}
/* Secundario: contorno vino; al pasar el mouse se rellena */
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-secondaryFormSubmit"] {
    background-color: var(--blanco);
    color: var(--vino);
    border: 1.5px solid var(--vino);
    border-radius: 4px;
    transition: background-color 0.2s, color 0.2s;
}
[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
    background-color: var(--vino);
    border-color: var(--vino);
    color: var(--blanco);
}
/* Botón deshabilitado = libro que ya está en el chat */
[data-testid="stBaseButton-secondary"]:disabled {
    background-color: var(--vino) !important;
    border-color: var(--vino) !important;
    color: var(--blanco) !important;
    opacity: 1 !important;
}
/* Botones de acción rápida del chat: sin mayúsculas para que el texto quepa */
[class*="st-key-acciones"] [data-testid^="stBaseButton"] {
    padding-left: 0.4rem;
    padding-right: 0.4rem;
}
[class*="st-key-acciones"] [data-testid^="stBaseButton"] p,
[class*="st-key-acciones"] [data-testid^="stBaseButton"] div {
    text-transform: none;
    letter-spacing: 0;
    font-size: 0.84rem;
    white-space: normal;
    overflow: visible;
    text-overflow: clip;
}
/* Terciario: solo texto (ej. "Volver al inicio") */
[data-testid="stBaseButton-tertiary"] { color: var(--grafito); }
[data-testid="stBaseButton-tertiary"]:hover { color: var(--vino); }

/* ---------- Elementos reutilizables ---------- */
/* Texto blanco sobre bloque vino (como "DE CAMBIOS" en la web de la UTP) */
.resaltado {
    display: inline-block;
    background-color: var(--vino);
    color: var(--blanco);
    padding: 0.05em 0.35em 0.12em;
}
/* Etiqueta blanca con texto negro */
.chip {
    display: inline-block;
    background-color: var(--blanco);
    color: var(--negro);
    font-weight: 700;
    padding: 0.35rem 0.8rem;
    font-size: 0.92rem;
}
.chip-flecha {
    display: inline-block;
    background-color: var(--vino);
    color: var(--blanco);
    font-weight: 700;
    padding: 0.35rem 0.6rem;
    font-size: 0.92rem;
}
/* Etiqueta pequeña en vino con la flecha ↘ */
.etiqueta {
    color: var(--vino);
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: 0.8rem;
    font-weight: 700;
}
.etiqueta::before, .titulo-seccion::before {
    content: "";
    display: inline-block;
    width: 0.95em; height: 0.95em;
    background: var(--flecha-vino) center / contain no-repeat;
    margin-right: 0.45rem;
    vertical-align: -0.1em;
}

/* ---------- Pantalla de inicio ---------- */
/* Portada oscura a todo el ancho */
.hero {
    width: 100vw;
    margin-left: calc(50% - 50vw);
    background-color: var(--negro);
    background-image: var(--fondo-oscuro);
    padding: 3rem 1.5rem 7rem;
    text-align: center;
    color: var(--blanco);
}
.hero .logo { filter: drop-shadow(0 10px 24px rgba(0, 0, 0, 0.6)); }
.hero .marca { margin-top: 1.1rem; }
.hero .flecha {
    width: 40px; height: 40px;
    margin: 1.6rem auto 0.5rem;
    background: var(--flecha-blanca) center / contain no-repeat;
}
.hero .titular {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    font-size: 4.4rem;
    line-height: 0.98;
    letter-spacing: -1px;
}
.hero .titular .resaltado { margin-top: 0.12em; }
.hero .frase { font-size: 1.3rem; max-width: 640px; margin: 1.5rem auto 0; opacity: 0.9; }
.hero .chips {
    display: flex; justify-content: center; align-items: center;
    flex-wrap: wrap; gap: 0.5rem;
    margin-top: 1.8rem;
}

/* Franja oscura con las 3 funciones en círculos (se monta sobre la portada) */
.franja {
    position: relative;
    width: min(1100px, 94%);
    margin: -4.8rem auto 0;
    background-color: var(--grafito);
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.25);
    padding: 1.4rem 2rem 2rem;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.6rem;
}
.franja .encabezado-franja {
    grid-column: 1 / -1;
    text-align: center;
    color: var(--blanco);
    font-weight: 700;
    font-size: 0.95rem;
    opacity: 0.85;
}
.funcion { text-align: center; color: var(--blanco); }
.funcion .circulo {
    width: 76px; height: 76px;
    border-radius: 50%;
    border: 2px solid var(--blanco);
    display: flex; align-items: center; justify-content: center;
    margin: 0 auto 0.9rem;
    transition: background-color 0.2s, border-color 0.2s;
}
.funcion:hover .circulo { background-color: var(--vino); border-color: var(--vino); }
.funcion .nombre {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    font-size: 1rem;
    margin-bottom: 0.45rem;
}
.funcion p { color: var(--blanco); font-size: 0.92rem; opacity: 0.72; line-height: 1.5; margin: 0; }

/* Sección "¿Qué es BiblioIA?" */
.seccion-centro { text-align: center; max-width: 780px; margin: 3.2rem auto 1.6rem; }
.seccion-centro .titulo {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    font-size: 2.3rem;
    line-height: 1.05;
    color: var(--grafito);
    margin: 0.7rem 0 1rem;
}
.seccion-centro p { font-size: 1.08rem; line-height: 1.75; color: var(--grafito); }
.pie {
    width: 100vw;
    margin: 3rem 0 0 calc(50% - 50vw);
    background-color: var(--negro);
    color: var(--blanco);
    text-align: center;
    padding: 1.4rem;
    font-size: 0.85rem;
}

/* ---------- Login ---------- */
.login-cabecera { text-align: center; margin: 1rem 0 1.2rem; }
.login-cabecera .titulo {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    font-size: 2rem;
    line-height: 1.15;
    color: var(--grafito);
    margin-top: 0.9rem;
}
.login-cabecera p { color: var(--grafito); opacity: 0.75; margin: 0.6rem 0 0; }
[data-testid="stForm"] {
    background-color: var(--blanco);
    border: none;
    border-top: 5px solid var(--vino);
    border-radius: 4px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.1);
    padding: 1.6rem 1.6rem 1.2rem;
}
.nota { text-align: center; font-size: 0.85rem; color: var(--grafito); opacity: 0.7; margin-top: 0.9rem; }

/* ---------- Paneles (estudiante / administrador) ---------- */
/* Encabezado oscuro con chip, saludo en mayúsculas y nombre resaltado */
.encabezado-pagina {
    background-color: var(--negro);
    background-image: var(--fondo-oscuro);
    color: var(--blanco);
    padding: 1.8rem 2rem;
    margin: 0.2rem 0 1rem;
}
.encabezado-pagina .saludo {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    font-size: 2.4rem;
    line-height: 1.1;
    margin-top: 0.8rem;
}
.encabezado-pagina p { color: var(--blanco); opacity: 0.75; margin: 0.7rem 0 0; }

/* Títulos de sección en mayúsculas con la flecha ↘ */
.titulo-seccion {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    font-size: 1.15rem;
    color: var(--grafito);
    margin: 0.5rem 0 0.25rem;
}
.descripcion-seccion { color: var(--grafito); opacity: 0.7; font-size: 0.93rem; margin-bottom: 0.9rem; }

/* Pestañas en mayúsculas */
[data-baseweb="tab-list"] { gap: 0.8rem; }
button[data-baseweb="tab"] p {
    font-size: 0.92rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
button[data-baseweb="tab"][aria-selected="true"] p { color: var(--vino); }

/* Tarjetas de libros: borde izquierdo vino de 5px y sombra suave */
.tarjeta {
    background-color: var(--blanco);
    border-left: 5px solid var(--vino);
    border-radius: 4px;
    box-shadow: var(--sombra);
    padding: 1rem 1.2rem;
    margin-bottom: 0.5rem;
    min-height: 150px;
}
.tarjeta.activa { background-color: var(--vino-suave); box-shadow: 0 0 0 2px var(--vino); }
.tarjeta .curso-libro {
    color: var(--vino);
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-bottom: 0.3rem;
}
.tarjeta .titulo-libro { font-size: 1.12rem; font-weight: 700; color: var(--grafito); margin-bottom: 0.2rem; }
.tarjeta .meta { font-size: 0.86rem; color: var(--grafito); opacity: 0.7; margin-bottom: 0.7rem; }

/* Etiquetas de estado (Disponible / Prestado) */
.estado {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}
.disponible { background-color: var(--gris); color: var(--grafito); border: 1px solid rgba(29, 31, 32, 0.25); }
.prestado   { background-color: var(--vino); color: var(--blanco); border: 1px solid var(--vino); }

/* Zona para subir PDF */
[data-testid="stFileUploaderDropzone"] {
    background-color: var(--gris);
    border: 1.5px dashed var(--vino);
    border-radius: 4px;
}

/* ---------- Chat ---------- */
.pildora-libro {
    display: inline-block;
    background-color: var(--negro);
    color: var(--blanco);
    padding: 0.35rem 0.9rem;
    font-size: 0.85rem;
    font-weight: 700;
    margin-bottom: 0.8rem;
}
[data-testid="stChatMessage"] { border-radius: 6px; padding: 0.8rem 1rem; }
/* Mensajes del usuario con fondo vino muy suave; los de la IA en gris */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background-color: var(--vino-suave);
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    background-color: var(--gris);
}
[data-testid="stChatMessageAvatarUser"] { background-color: var(--vino); color: var(--blanco); }
[data-testid="stChatMessageAvatarAssistant"] { background-color: var(--grafito); color: var(--blanco); }

/* ---------- Monitoreo IoT ---------- */
[data-testid="stMetric"] {
    background-color: var(--gris);
    border-left: 5px solid var(--vino);
    border-radius: 4px;
    padding: 1rem 1.2rem;
}
[data-testid="stMetricLabel"] p {
    text-transform: uppercase;
    letter-spacing: 1px;
    font-size: 0.78rem;
    font-weight: 700;
}
[data-testid="stMetricValue"] { color: var(--vino); font-family: var(--fuente-titulo); }

/* Alertas del bot (préstamos vencidos) y avisos del chat */
.alerta, .aviso {
    background-color: var(--vino-suave);
    border-left: 5px solid var(--vino);
    padding: 0.9rem 1.1rem;
    margin: 0.2rem 0 0.8rem;
    color: var(--grafito);
}
.aviso { font-size: 0.9rem; padding: 0.7rem 0.9rem; }
.alerta .titulo-alerta {
    font-family: var(--fuente-titulo);
    text-transform: uppercase;
    color: var(--vino);
    font-size: 1rem;
    margin-bottom: 0.3rem;
}
.alerta .detalle-alerta { font-size: 0.88rem; opacity: 0.8; margin-bottom: 0.4rem; }
.alerta ul { margin: 0; padding-left: 1.2rem; }
.alerta li { margin: 0.15rem 0; }
.sin-alertas {
    background-color: var(--gris);
    border-left: 5px solid var(--grafito);
    padding: 0.8rem 1.1rem;
    margin: 0.2rem 0 0.8rem;
    color: var(--grafito);
}

/* Indicador "EN VIVO" con un punto que late */
.en-vivo {
    display: inline-flex; align-items: center; gap: 0.5rem;
    font-size: 0.78rem; font-weight: 700; letter-spacing: 1.5px;
    color: var(--vino);
}
.en-vivo .punto {
    width: 9px; height: 9px; border-radius: 50%;
    background-color: var(--vino);
    animation: latido 1.4s infinite;
}
.en-vivo.pausa { color: var(--grafito); opacity: 0.6; }
.en-vivo.pausa .punto { background-color: var(--grafito); animation: none; }
@keyframes latido {
    0%   { box-shadow: 0 0 0 0 rgba(122, 3, 25, 0.55); }
    70%  { box-shadow: 0 0 0 9px rgba(122, 3, 25, 0); }
    100% { box-shadow: 0 0 0 0 rgba(122, 3, 25, 0); }
}

/* ---------- Barra lateral: grafito con texto blanco ---------- */
section[data-testid="stSidebar"] { background-color: var(--grafito); }
section[data-testid="stSidebar"] * { color: var(--blanco); }
section[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
    background-color: transparent;
    border: 1.5px solid rgba(255, 255, 255, 0.45);
}
section[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover {
    background-color: var(--vino);
    border-color: var(--vino);
}
.sidebar-marca {
    display: flex; align-items: center; gap: 0.7rem;
    font-family: var(--fuente-titulo); font-size: 1.3rem; text-transform: uppercase;
    margin-bottom: 1.4rem;
}
.dato-sesion {
    background-color: rgba(255, 255, 255, 0.06);
    border-left: 3px solid var(--vino);
    padding: 0.6rem 0.8rem;
    margin-bottom: 0.6rem;
}
.dato-sesion .k { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 1.5px; opacity: 0.6; }
.dato-sesion .v { font-weight: 600; font-size: 0.98rem; word-break: break-word; }
</style>
"""


def aplicar_estilos():
    """Inyecta la hoja de estilos en la página (se llama una vez al inicio de app.py)."""
    st.markdown(CSS, unsafe_allow_html=True)


def logo_svg(tamano):
    """
    Logo original de BiblioIA dibujado en SVG (sin imágenes externas):
    un libro abierto. La página izquierda (vino) tiene líneas de texto y la
    derecha (grafito) tiene circuitos: el libro + la inteligencia artificial.
    La estrella de arriba representa la IA generativa.
    """
    return (
        f'<svg class="logo" width="{tamano}" height="{tamano}" viewBox="0 0 120 120" '
        'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Logo de BiblioIA">'
        '<circle cx="60" cy="60" r="58" fill="#FFFFFF"/>'
        '<circle cx="60" cy="60" r="52" fill="none" stroke="#7A0319" stroke-width="1.5" opacity="0.25"/>'
        '<g transform="translate(60 62) scale(0.88) translate(-60 -53)">'
        '<path d="M60 12 L63 19 L70 22 L63 25 L60 32 L57 25 L50 22 L57 19 Z" fill="#7A0319"/>'
        '<path d="M58 46 Q40 36 20 38 L20 86 Q40 84 58 94 Z" fill="#7A0319"/>'
        '<path d="M62 46 Q80 36 100 38 L100 86 Q80 84 62 94 Z" fill="#1D1F20"/>'
        '<g stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" fill="none">'
        '<path d="M27 53 Q38 50 51 56"/><path d="M27 63 Q38 60 51 66"/><path d="M27 73 Q38 70 51 76"/>'
        '<path d="M69 53 H79 L85 47"/><path d="M69 63 H88"/><path d="M69 73 H78 L84 79"/>'
        '</g>'
        '<g fill="#FFFFFF"><circle cx="86.5" cy="45.5" r="2.7"/>'
        '<circle cx="90.5" cy="63" r="2.7"/><circle cx="85.5" cy="80.5" r="2.7"/></g>'
        '</g></svg>'
    )


# Iconos de línea blancos (SVG) para la franja de funciones de la portada
ICONOS = {
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
    "reporte": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13h7M9 17h7"/>',
    "iot": ('<circle cx="12" cy="18" r="1.6"/><path d="M8.6 14.6a4.8 4.8 0 0 1 6.8 0"/>'
            '<path d="M5.6 11.6a9 9 0 0 1 12.8 0"/><path d="M2.8 8.6a13 13 0 0 1 18.4 0"/>'),
}


def icono_svg(nombre):
    return (
        '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" '
        f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONOS[nombre]}</svg>'
    )


def html(codigo):
    """Muestra un bloque HTML propio (las clases CSS están definidas arriba)."""
    st.markdown(codigo, unsafe_allow_html=True)


def titulo_seccion(texto, descripcion=None):
    """Título de sección con la barrita vino y una descripción opcional."""
    bloque = f'<div class="titulo-seccion">{texto}</div>'
    if descripcion:
        bloque += f'<div class="descripcion-seccion">{descripcion}</div>'
    html(bloque)
