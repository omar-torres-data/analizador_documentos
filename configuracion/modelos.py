"""Modelos de inteligencia artificial: Claude y vectorización (embeddings).

Para agregar un modelo de Claude basta con una línea en MODELOS_DISPONIBLES.
"""

import os

# ── Claude ──
# Clave: identificador exacto del modelo. Valor: nombre visible en la interfaz.
MODELOS_DISPONIBLES = {
    "claude-haiku-5-5": "Claude Haiku 5.5 · rápido y económico",
    "claude-sonnet-5-5": "Claude Sonnet 5.5 · equilibrado",
    "claude-opus-5-5": "Claude Opus 5.5 · máxima calidad",
    "claude-fable-5-2": "Claude Fable 5.2 · el más capaz",
}
# Modelo con el que arranca la conversación.
MODELO_POR_DEFECTO = "claude-haiku-5-5"
# Modelo que detecta la especialidad, los temas y el resumen de cada documento.
MODELO_CLASIFICADOR = "claude-haiku-5-5"
# Longitud máxima de cada respuesta del chat.
MAX_TOKENS = 2000
# Esfuerzo de razonamiento: "low", "medium" o "high".
ESFUERZO = "low"

# ── Vectorización (embeddings) ──
# "local":  multilingual-e5-small, gratis, sin clave ni límites.
# "voyage": voyage-4 de Voyage AI, requiere VOYAGE_API_KEY.
# Se elige en la interfaz; este es el modo con el que arranca. La variable de
# entorno PROVEEDOR_EMBEDDINGS tiene prioridad sobre este valor.
PROVEEDOR_POR_DEFECTO = "local"

OPCIONES_EMBEDDINGS = {
    "local": {
        "nombre": "Local (gratis)",
        "modelo": "intfloat/multilingual-e5-small",
        # Similitud coseno mínima para considerar relevante un fragmento.
        "umbral": 0.82,
    },
    "voyage": {
        "nombre": "Voyage AI",
        "modelo": "voyage-4",
        "umbral": 0.30,
    },
}


def elegir_proveedor_embeddings():
    """Elige el modo de vectorización inicial: variable de entorno o valor por defecto.

    Returns:
        str: "local" o "voyage". Un valor no reconocido usa PROVEEDOR_POR_DEFECTO.
    """
    valor = os.environ.get("PROVEEDOR_EMBEDDINGS", PROVEEDOR_POR_DEFECTO).strip().lower()
    if valor in OPCIONES_EMBEDDINGS:
        return valor
    return PROVEEDOR_POR_DEFECTO


def obtener_modelo_embeddings(proveedor):
    """Nombre del modelo de embeddings de un modo de vectorización.

    Args:
        proveedor: "local" o "voyage".

    Returns:
        str: Identificador del modelo.
    """
    return str(OPCIONES_EMBEDDINGS[proveedor]["modelo"])


def obtener_umbral(proveedor):
    """Similitud mínima para considerar relevante un fragmento.

    Args:
        proveedor: "local" o "voyage".

    Returns:
        float: Umbral de relevancia.
    """
    return float(OPCIONES_EMBEDDINGS[proveedor]["umbral"])
