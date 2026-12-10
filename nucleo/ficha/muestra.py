"""Texto del PDF que se envía al modelo: el inicio (datos) y el final (referencias)."""

from configuracion.ficha_tecnica import CARACTERES_MAXIMOS_MUESTRA, PAGINAS_FINALES, PAGINAS_INICIALES


def unir_paginas(paginas):
    """Une páginas marcando su número.

    Args:
        paginas: Lista de Document con metadata pagina.

    Returns:
        str: Texto con marcas "[Página n]".
    """
    partes = []
    for pagina in paginas:
        partes.append(f"[Página {pagina.metadata['pagina']}]\n{pagina.page_content.strip()}")
    return "\n\n".join(partes)


def extraer_muestra(paginas):
    """Toma las primeras y las últimas páginas, sin repetir y con un tope de caracteres.

    Args:
        paginas: Lista de Document del PDF.

    Returns:
        str: Texto de muestra.
    """
    if len(paginas) <= PAGINAS_INICIALES + PAGINAS_FINALES:
        elegidas = paginas
    else:
        elegidas = paginas[:PAGINAS_INICIALES] + paginas[-PAGINAS_FINALES:]
    return unir_paginas(elegidas)[:CARACTERES_MAXIMOS_MUESTRA]
