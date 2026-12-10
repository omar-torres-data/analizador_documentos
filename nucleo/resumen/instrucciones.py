"""Instrucciones para el modelo al resumir."""

from configuracion.resumen import PALABRAS_POR_PAGINA


def instrucciones_resumen_final(nombre_documento, idioma, paginas):
    """Instrucciones para escribir el resumen final.

    Args:
        nombre_documento: Nombre del archivo.
        idioma: Nombre del idioma, por ejemplo "Inglés".
        paginas: Páginas que debe ocupar el resumen.

    Returns:
        str: Instrucciones para el modelo.
    """
    palabras = paginas * PALABRAS_POR_PAGINA
    minimo = int(palabras * 0.8)
    return (
        f"Escribe un resumen del documento «{nombre_documento}».\n\n"
        "Reglas:\n"
        f"1. Escribe TODO el resumen en {idioma}, aunque el documento esté en otro idioma.\n"
        f"2. Extensión: entre {minimo} y {palabras} palabras ({paginas} página(s)). "
        "No superes el máximo.\n"
        "3. Usa solo la información del documento. No inventes datos.\n"
        "4. Formato Markdown: secciones con ## (sin título principal), párrafos claros y "
        "viñetas cuando ayuden.\n"
        "5. Incluye: idea central, puntos clave y conclusiones.\n"
        "6. Entrega solo el resumen, sin comentarios antes ni después.\n"
    )


def instrucciones_resumen_parcial(numero, total):
    """Instrucciones para resumir un bloque de un documento largo.

    Args:
        numero: Número del bloque (desde 1).
        total: Cantidad de bloques.

    Returns:
        str: Instrucciones para el modelo.
    """
    return (
        f"Este es el bloque {numero} de {total} de un documento largo. Toma notas detalladas "
        "de sus ideas, datos y conclusiones, indicando las páginas. Solo las notas."
    )
