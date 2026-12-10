"""Textos visibles: nombres de modelos, modos, fechas y cantidades."""

from configuracion.modelos import MODELOS_DISPONIBLES, OPCIONES_EMBEDDINGS

MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


def formatear_modelo(nombre_modelo):
    """Nombre y descripción de un modelo de Claude.

    Args:
        nombre_modelo: Identificador del modelo.

    Returns:
        str: Por ejemplo "Claude Haiku 5.5 · rápido y económico".
    """
    return MODELOS_DISPONIBLES.get(nombre_modelo, nombre_modelo)


def nombre_corto_modelo(nombre_modelo):
    """Nombre de un modelo de Claude sin la descripción.

    Args:
        nombre_modelo: Identificador del modelo.

    Returns:
        str: Por ejemplo "Claude Haiku 5.5".
    """
    return formatear_modelo(nombre_modelo).split(" · ")[0]


def formatear_proveedor(proveedor):
    """Nombre visible de un modo de vectorización.

    Args:
        proveedor: "local" o "voyage".

    Returns:
        str: Por ejemplo "Local (gratis)".
    """
    return str(OPCIONES_EMBEDDINGS[proveedor]["nombre"])


def formatear_fecha(fecha):
    """Escribe una fecha en español.

    Args:
        fecha: Objeto date.

    Returns:
        str: Por ejemplo "10 de diciembre de 2026".
    """
    return f"{fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}"
