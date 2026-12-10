"""Texto de un PDF preparado para resumirlo."""

from nucleo.documentos.lector_pdf import cargar_pdf


def leer_texto_por_paginas(ruta):
    """Lee el texto del PDF marcando dónde empieza cada página.

    Args:
        ruta: Path del PDF.

    Returns:
        str: Texto completo con marcas "[Página n]".
    """
    partes = []
    for pagina in cargar_pdf(ruta, ruta.name):
        partes.append(f"[Página {pagina.metadata['pagina']}]\n{pagina.page_content.strip()}")
    return "\n\n".join(partes)


def dividir_en_bloques(texto, maximo_caracteres):
    """Divide un texto largo en bloques sin cortar párrafos.

    Args:
        texto: Texto completo.
        maximo_caracteres: Tamaño máximo aproximado de cada bloque.

    Returns:
        list[str]: Bloques en orden.
    """
    bloques = []
    actual = ""
    for parrafo in texto.split("\n\n"):
        if actual and len(actual) + len(parrafo) > maximo_caracteres:
            bloques.append(actual)
            actual = ""
        actual = f"{actual}\n\n{parrafo}" if actual else parrafo
    if actual:
        bloques.append(actual)
    return bloques
