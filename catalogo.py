"""
catalogo.py - Datos compartidos por la app (app.py) y el sensor (sensor_iot.py).

Los títulos de los libros se escriben UNA sola vez aquí: así el sensor y la app
nunca se descoordinan. Este archivo solo usa Python estándar (el sensor no
necesita instalar nada).
"""

# Archivo donde el sensor guarda sus lecturas y la app las lee
ARCHIVO_EVENTOS = "eventos.json"

# Formato de fecha y hora de cada evento del sensor
FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


# Catálogo de libros de los cursos (el resumen sirve de contexto para la IA)
LIBROS = [
    # ---------------- Ciencias básicas ----------------
    {
        "titulo": "Química",
        "autor": "Raymond Chang",
        "curso": "Química General",
        "area": "Ciencias básicas",
        "sinopsis": (
            "Texto introductorio de química general. Empieza con la química como estudio del "
            "cambio, la materia y su medición. Luego estudia átomos, moléculas e iones; las "
            "relaciones de masa en las reacciones químicas (el mol, estequiometría, reactivo "
            "limitante y rendimiento); las reacciones en disolución acuosa (precipitación, "
            "ácido-base y óxido-reducción); los gases y sus leyes; la termoquímica y la entalpía; "
            "la teoría cuántica y la configuración electrónica; la tabla periódica; el enlace "
            "químico y la geometría molecular; las fuerzas intermoleculares, líquidos, sólidos y "
            "disoluciones. Termina con la cinética química, el equilibrio químico, ácidos y bases, "
            "la termodinámica (entropía y energía libre) y la electroquímica (celdas galvánicas y "
            "electrólisis)."
        ),
    },
    {
        "titulo": "Cálculo de una variable",
        "autor": "James Stewart",
        "curso": "Cálculo I",
        "area": "Ciencias básicas",
        "sinopsis": (
            "Libro de cálculo diferencial e integral de una variable. Empieza con funciones y "
            "modelos matemáticos (lineales, polinomiales, exponenciales y logarítmicas). Luego "
            "desarrolla los límites y la continuidad, la derivada como razón de cambio y pendiente "
            "de la recta tangente, y las reglas de derivación (producto, cociente, regla de la "
            "cadena y derivación implícita). Sigue con las aplicaciones de la derivada: máximos y "
            "mínimos, teorema del valor medio, trazado de curvas, optimización y regla de "
            "L'Hôpital. Después presenta la integral definida, las sumas de Riemann y el teorema "
            "fundamental del cálculo; las aplicaciones de la integral (áreas, volúmenes y trabajo); "
            "las técnicas de integración (sustitución, por partes y fracciones parciales) y, al "
            "final, ecuaciones diferenciales, sucesiones y series infinitas, incluidas las series "
            "de Taylor."
        ),
    },
    {
        "titulo": "Álgebra lineal y sus aplicaciones",
        "autor": "David C. Lay",
        "curso": "Álgebra Lineal",
        "area": "Ciencias básicas",
        "sinopsis": (
            "Introducción al álgebra lineal con aplicaciones en ingeniería, economía y computación. "
            "Inicia con los sistemas de ecuaciones lineales, la reducción por filas y la forma "
            "escalonada, los vectores, la ecuación matricial Ax = b, la independencia lineal y las "
            "transformaciones lineales. Continúa con el álgebra de matrices (operaciones, matriz "
            "inversa y factorización LU), los determinantes y la regla de Cramer, los espacios "
            "vectoriales (subespacios, bases, dimensión y rango), los valores y vectores propios y "
            "la diagonalización, y la ortogonalidad (proyecciones, proceso de Gram-Schmidt y "
            "mínimos cuadrados). Termina con matrices simétricas y formas cuadráticas."
        ),
    },
    {
        "titulo": "Física universitaria",
        "autor": "Sears, Zemansky, Young y Freedman",
        "curso": "Física I",
        "area": "Ciencias básicas",
        "sinopsis": (
            "Texto de física para ciencias e ingeniería. La primera parte trata la mecánica: "
            "unidades y vectores, movimiento en una y dos dimensiones, leyes de Newton y sus "
            "aplicaciones, trabajo y energía cinética, energía potencial y conservación de la "
            "energía, momento lineal y choques, rotación de cuerpos rígidos, equilibrio, "
            "gravitación y movimiento periódico. Después estudia la mecánica de fluidos, las ondas "
            "mecánicas y el sonido, y la termodinámica (temperatura, calor, primera y segunda ley). "
            "El segundo volumen abarca electricidad y magnetismo (carga, campo eléctrico, ley de "
            "Gauss, potencial, circuitos, campo magnético e inducción), óptica y física moderna."
        ),
    },
    {
        "titulo": "Probabilidad y estadística para ingeniería y ciencias",
        "autor": "Walpole, Myers, Myers y Ye",
        "curso": "Estadística",
        "area": "Ciencias básicas",
        "sinopsis": (
            "Introducción a la probabilidad y la estadística aplicadas a la ingeniería. Comienza "
            "con la estadística descriptiva y el muestreo. Luego trata la probabilidad (espacio "
            "muestral, técnicas de conteo, probabilidad condicional y regla de Bayes), las "
            "variables aleatorias, la esperanza matemática y las distribuciones discretas "
            "(binomial y Poisson) y continuas (normal, exponencial, t de Student y chi cuadrada). "
            "Sigue con las distribuciones muestrales y el teorema del límite central, la "
            "estimación con intervalos de confianza, las pruebas de hipótesis, la regresión lineal "
            "simple y múltiple, el análisis de varianza (ANOVA), el diseño de experimentos y el "
            "control estadístico de la calidad."
        ),
    },
    # ---------------- Sistemas y Software ----------------
    {
        "titulo": "Ingeniería del software: un enfoque práctico",
        "autor": "Roger S. Pressman",
        "curso": "Ingeniería de Software",
        "area": "Sistemas y Software",
        "sinopsis": (
            "Guía del proceso de desarrollo de software. Explica la naturaleza del software y la "
            "ingeniería de software; los modelos de proceso (cascada, incremental, evolutivo y "
            "espiral) y el desarrollo ágil (Programación Extrema y Scrum). Después aborda la "
            "ingeniería de requerimientos y el modelado con casos de uso y UML; los conceptos de "
            "diseño, el diseño arquitectónico, de componentes y de interfaz de usuario; la gestión "
            "de la calidad, las revisiones técnicas y las estrategias y técnicas de prueba (caja "
            "blanca y caja negra). Termina con la gestión de proyectos: métricas, estimación de "
            "costos, calendarización, gestión de riesgos y mantenimiento del software."
        ),
    },
    {
        "titulo": "Código limpio",
        "autor": "Robert C. Martin",
        "curso": "Programación",
        "area": "Sistemas y Software",
        "sinopsis": (
            "Manual de buenas prácticas para escribir software legible y mantenible. Sus "
            "capítulos tratan sobre nombres significativos para variables y funciones, "
            "funciones pequeñas que hacen una sola cosa, comentarios útiles (y cuándo "
            "evitarlos), formato del código, objetos y estructuras de datos, manejo de "
            "errores con excepciones, pruebas unitarias con TDD, clases cohesivas y "
            "refactorización continua. Incluye casos prácticos de limpieza de código y una "
            "lista de 'olores' (code smells) que indican problemas de diseño."
        ),
    },
    {
        "titulo": "Introducción a los algoritmos",
        "autor": "Cormen, Leiserson, Rivest y Stein",
        "curso": "Algoritmos y Estructuras de Datos",
        "area": "Sistemas y Software",
        "sinopsis": (
            "Referencia clásica sobre diseño y análisis de algoritmos. La primera parte presenta "
            "los fundamentos: el papel de los algoritmos, el ordenamiento por inserción y por "
            "mezcla, el crecimiento de funciones (notación O grande) y la técnica de divide y "
            "vencerás con recurrencias. Luego estudia algoritmos de ordenamiento (heapsort, "
            "quicksort y ordenamiento en tiempo lineal) y estructuras de datos (pilas, colas, "
            "listas enlazadas, tablas hash, árboles binarios de búsqueda y árboles rojo-negro). "
            "Continúa con la programación dinámica, los algoritmos voraces y el análisis "
            "amortizado; los algoritmos de grafos (búsqueda en anchura y en profundidad, árboles "
            "de expansión mínima, caminos más cortos con Dijkstra y Bellman-Ford, y flujo máximo) "
            "y termina con temas como la NP-completitud."
        ),
    },
    {
        "titulo": "Redes de computadoras",
        "autor": "Andrew S. Tanenbaum",
        "curso": "Redes y Comunicaciones",
        "area": "Sistemas y Software",
        "sinopsis": (
            "Explica cómo funcionan las redes de computadoras siguiendo el modelo por capas. "
            "Introduce los usos de las redes, el hardware y software de red y los modelos de "
            "referencia OSI y TCP/IP. Luego recorre la capa física (medios de transmisión y "
            "modulación), la capa de enlace de datos (detección y corrección de errores y "
            "protocolos de ventana deslizante), la subcapa de control de acceso al medio "
            "(Ethernet y redes inalámbricas 802.11), la capa de red (enrutamiento, control de "
            "congestión, IP y direccionamiento), la capa de transporte (TCP y UDP) y la capa de "
            "aplicación (DNS, correo electrónico y la web). Termina con la seguridad en redes: "
            "criptografía, firmas digitales y protocolos de autenticación."
        ),
    },
    {
        "titulo": "Fundamentos de sistemas de bases de datos",
        "autor": "Ramez Elmasri y Shamkant B. Navathe",
        "curso": "Base de Datos",
        "area": "Sistemas y Software",
        "sinopsis": (
            "Texto de referencia sobre el diseño y uso de bases de datos. Comienza con los "
            "conceptos y la arquitectura de los sistemas de bases de datos. Luego enseña el "
            "modelado conceptual con el modelo entidad-relación (ER) y el ER extendido, el modelo "
            "relacional y sus restricciones, el álgebra y el cálculo relacional, y el lenguaje SQL "
            "(consultas, vistas, restricciones y disparadores). Continúa con el diseño mediante "
            "dependencias funcionales y normalización (1FN, 2FN, 3FN y FNBC), el almacenamiento "
            "en archivos y los índices, el procesamiento y la optimización de consultas, y el "
            "procesamiento de transacciones con control de concurrencia y recuperación."
        ),
    },
    # ---------------- Ingeniería ----------------
    {
        "titulo": "Investigación de operaciones",
        "autor": "Hamdy A. Taha",
        "curso": "Investigación de Operaciones",
        "area": "Ingeniería",
        "sinopsis": (
            "Introducción a los modelos matemáticos para la toma de decisiones. Inicia con qué es "
            "la investigación de operaciones y la modelación con programación lineal; resuelve "
            "modelos con el método gráfico y el método símplex, y estudia la dualidad y el "
            "análisis de sensibilidad. Luego trata los modelos de transporte y de asignación, los "
            "modelos de redes (ruta más corta, árbol de expansión mínima, flujo máximo, y CPM y "
            "PERT para proyectos), la programación entera, la programación dinámica, los modelos "
            "de inventario, la teoría de decisiones, los sistemas de colas y la simulación."
        ),
    },
    {
        "titulo": "Mecánica vectorial para ingenieros: Estática",
        "autor": "Ferdinand P. Beer y E. Russell Johnston",
        "curso": "Estática",
        "area": "Ingeniería",
        "sinopsis": (
            "Curso de estática para estudiantes de ingeniería. Comienza con los principios de la "
            "mecánica y la estática de partículas: fuerzas en el plano y en el espacio, y "
            "equilibrio de una partícula. Luego estudia los cuerpos rígidos y los sistemas "
            "equivalentes de fuerzas (momento de una fuerza y pares), el equilibrio de cuerpos "
            "rígidos en dos y tres dimensiones, y las fuerzas distribuidas con centroides y "
            "centros de gravedad. Continúa con el análisis de estructuras (armaduras por el método "
            "de nodos y de secciones, armazones y máquinas), las fuerzas en vigas y cables "
            "(diagramas de fuerza cortante y momento flector), la fricción, los momentos de "
            "inercia y el método del trabajo virtual."
        ),
    },
    {
        "titulo": "Electrónica: teoría de circuitos y dispositivos electrónicos",
        "autor": "Robert L. Boylestad y Louis Nashelsky",
        "curso": "Electrónica",
        "area": "Ingeniería",
        "sinopsis": (
            "Libro base de electrónica analógica. Comienza con los diodos semiconductores y sus "
            "aplicaciones (rectificadores, recortadores, sujetadores y diodos Zener). Luego estudia "
            "el transistor bipolar de unión (BJT): construcción, polarización de cd, y modelado y "
            "análisis de ca de amplificadores. Continúa con los transistores de efecto de campo "
            "(JFET y MOSFET) y su polarización, la respuesta en frecuencia de los amplificadores, "
            "los amplificadores de potencia, los amplificadores operacionales y sus aplicaciones, "
            "y las fuentes de alimentación reguladas."
        ),
    },
    # ---------------- Negocios y Humanidades ----------------
    {
        "titulo": "Principios de economía",
        "autor": "N. Gregory Mankiw",
        "curso": "Economía",
        "area": "Negocios y Humanidades",
        "sinopsis": (
            "Introducción a la economía. Parte de los diez principios de la economía, del "
            "pensamiento como economista y de las ganancias del comercio. Luego desarrolla la "
            "oferta y la demanda, la elasticidad, los controles de precios y los impuestos, el "
            "excedente del consumidor y del productor y la eficiencia de los mercados. Continúa "
            "con las externalidades y los bienes públicos, los costos de producción, la "
            "competencia perfecta y el monopolio. En la parte de macroeconomía estudia el producto "
            "bruto interno (PBI), el costo de vida y la inflación, el crecimiento económico, el "
            "ahorro y la inversión, el desempleo, el sistema monetario y la demanda y oferta "
            "agregadas."
        ),
    },
    {
        "titulo": "Metodología de la investigación",
        "autor": "Hernández Sampieri, Fernández y Baptista",
        "curso": "Metodología de la Investigación",
        "area": "Negocios y Humanidades",
        "sinopsis": (
            "Manual para elaborar trabajos de investigación y tesis. Explica los enfoques "
            "cuantitativo, cualitativo y mixto. En la ruta cuantitativa enseña a generar la idea, "
            "plantear el problema (objetivos, preguntas y justificación), desarrollar el marco "
            "teórico, definir el alcance, formular hipótesis y variables, elegir el diseño de "
            "investigación (experimental o no experimental), seleccionar la muestra, recolectar "
            "datos con instrumentos confiables y válidos, analizarlos y elaborar el reporte de "
            "resultados. En la ruta cualitativa describe el muestreo, la recolección y el análisis "
            "de datos cualitativos, y diseños como la teoría fundamentada, la etnografía y la "
            "investigación-acción."
        ),
    },
]


# Áreas para el filtro del catálogo (en el mismo orden en que aparecen arriba)
AREAS = list(dict.fromkeys(libro["area"] for libro in LIBROS))


# Solo los títulos (los usa el sensor RFID)
TITULOS = [libro["titulo"] for libro in LIBROS]
