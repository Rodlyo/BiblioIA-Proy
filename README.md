# BiblioIA – Biblioteca Inteligente

Proyecto final · Herramientas de Desarrollo Profesional TIC · UTP

BiblioIA es la biblioteca inteligente de los cursos de la universidad. Integra tres ejes:

| Eje | Qué hace | Dónde está |
|---|---|---|
| **IoT** | Un lector RFID simulado registra préstamos y devoluciones; la app los muestra en un dashboard en tiempo real | `sensor_iot.py`, `iot.py`, `vistas/admin.py` |
| **IA generativa + prompt engineering** | Chat sobre el libro de un curso (o un PDF propio) y asistente que analiza los préstamos para el administrador | `ia.py`, `vistas/estudiante.py`, `vistas/admin.py` |
| **Automatización (RPA)** | Bot que detecta préstamos vencidos y genera recordatorios; reporte automático en TXT/CSV y envío por correo | `automatizacion.py` |

Los ejes están conectados: la IA conoce el estado del sensor (avisa si un libro está prestado y solo recomienda libros disponibles), el asistente del administrador responde con los datos del sensor y el bot usa esas lecturas para detectar vencimientos.

## Estructura

```
app.py              Arranque de la app y enrutador de pantallas
catalogo.py         Los 15 libros de los cursos (lo usan la app y el sensor)
config.py           Claves, cuentas y constantes (plazos, límites de la IA…)
estilos.py          CSS, logo y ayudas visuales
iot.py              Lectura de eventos del sensor, estado de libros, vencidos
ia.py               Conexión con Groq, prompts y contexto para la IA
automatizacion.py   Bot de alertas, reportes y correo
vistas/
  comunes.py        Sesión, barra lateral, encabezado y chat con IA reutilizable
  inicio.py         Portada y login
  estudiante.py     Catálogo, chat sobre el libro y reporte
  admin.py          Dashboard IoT, estado del catálogo y asistente IA
sensor_iot.py       Sensor RFID simulado (solo Python estándar)
tests/              Pruebas automáticas
.streamlit/         config.toml (tema) y secrets.toml (claves, no se sube)
```

## Instalación y ejecución

```powershell
# 1. Activar el entorno virtual e instalar dependencias
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Terminal 1: sensor IoT (genera eventos.json cada 5 segundos)
python sensor_iot.py

# 3. Terminal 2: aplicación web (se abre en http://localhost:8501)
streamlit run app.py
```

## Configuración (`.streamlit/secrets.toml`)

```toml
GROQ_API_KEY = "gsk_..."                 # obligatoria (https://console.groq.com/keys)

# Opcional: envío del reporte por correo (Gmail con contraseña de aplicación)
SMTP_USER = "tu_correo@gmail.com"
SMTP_PASSWORD = "xxxx xxxx xxxx xxxx"

# Opcional: cambiar las cuentas de prueba
ESTUDIANTE_USER = "estudiante"
ESTUDIANTE_PASSWORD = "estudiante123"
ADMIN_USER = "admin"
ADMIN_PASSWORD = "admin123"
```

## Cuentas de prueba

| Rol | Usuario | Contraseña | Qué ve |
|---|---|---|---|
| Estudiante | `estudiante` | `estudiante123` | Catálogo, chat con IA, su reporte |
| Administrador | `admin` | `admin123` | Dashboard IoT, estado del catálogo, asistente IA |

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

Las pruebas no llaman a la IA (no gastan tokens). Verifican el sensor (coherencia de préstamos, recorte del archivo, reinicio) y la app (login y roles, catálogo y filtros, aviso de libro prestado, reporte, dashboard, bot de alertas, cierre de sesión).

## Notas técnicas

- **IA:** modelo `openai/gpt-oss-120b` en Groq, con la librería `openai` (API compatible). El plan gratuito permite 8 000 tokens por minuto, por eso se limita el largo de las respuestas, se envían solo los últimos 6 mensajes y el contexto del administrador va resumido.
- **Sensor:** guarda como máximo 100 eventos, pero nunca borra el préstamo de un libro que sigue prestado.
- **Dashboard:** se actualiza cada 2 segundos (el sensor escribe cada 5), así cada lectura aparece en 2 s como máximo.
- **Plazo de préstamo:** 2 minutos en la simulación (en la vida real serían días), para que en la demo se vean vencimientos.
