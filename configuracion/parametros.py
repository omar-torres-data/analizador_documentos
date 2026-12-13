"""Parámetros generales: nombre de la aplicación, fragmentación, búsqueda y clasificación."""

# ── Aplicación ──
NOMBRE_APLICACION = "Asistente documental"
LEMA_APLICACION = "con tus manuales"
LONGITUD_MAXIMA_MENSAJE = 2000

# ── Fragmentación de los documentos ──
TAMANO_FRAGMENTO = 800
SOLAPAMIENTO = 100

# ── Búsqueda ──
# Fragmentos que recibe el modelo en cada búsqueda.
K_FRAGMENTOS = 4
# Búsqueda híbrida: peso de cada lista en la fusión por rango recíproco (RRF).
PESO_BM25 = 0.5
PESO_SEMANTICO = 0.5

# ── Clasificación de documentos ──
PAGINAS_PARA_CLASIFICAR = 3
CARACTERES_PARA_CLASIFICAR = 6000
# Mínimo de caracteres de texto digital para no considerar el PDF escaneado.
MINIMO_CARACTERES_TEXTO = 50
