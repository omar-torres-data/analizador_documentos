"""Parámetros generales: nombre de la aplicación, fragmentación, búsqueda y clasificación."""

# ── Aplicación ──
NOMBRE_APLICACION = "Asistente documental"
LEMA_APLICACION = "con tus manuales"
LONGITUD_MAXIMA_MENSAJE = 2000

# ── Fragmentación de los documentos ──
TAMANO_FRAGMENTO = 800
SOLAPAMIENTO = 100

# ── Búsqueda (recuperación en dos etapas) ──
# Etapa 1, búsqueda híbrida: candidatos que trae cada búsqueda (BM25 y semántica).
K_CANDIDATOS = 10
# Peso de cada lista en la fusión por rango recíproco (RRF).
PESO_BM25 = 0.5
PESO_SEMANTICO = 0.5
# Fragmentos que recibe el modelo en cada búsqueda.
K_FINAL = 3

# Etapa 2, reranking: reordena los candidatos de la etapa 1 (no todo el documento).
USAR_RERANKER = True
# Proveedor del registro de rerankers (nucleo/preguntas/recuperacion/rerankers.py).
PROVEEDOR_RERANKER = "voyage"
MODELO_RERANKER = "rerank-3-lite"
# Nota mínima del reranker (relevance_score) para entregar un fragmento al modelo.
UMBRAL_RELEVANCIA = 0.5

# Muestra la página y la nota de cada fragmento en un desplegable debajo de la respuesta.
MODO_DIAGNOSTICO = False

# ── Clasificación de documentos ──
PAGINAS_PARA_CLASIFICAR = 3
CARACTERES_PARA_CLASIFICAR = 6000
# Mínimo de caracteres de texto digital para no considerar el PDF escaneado.
MINIMO_CARACTERES_TEXTO = 50
