"""Texto de un PDF preparado para resumirlo o traducirlo."""

from nucleo.documentos.lector_pdf import cargar_pdf


def esta_en_rango(numero, pagina_inicial, pagina_final):
    """Indica si una página está dentro del rango pedido.

    Args:
        numero: Número de la página (desde 1).
        pagina_inicial: Primera página pedida, o None para empezar desde la primera.
        pagina_final: Última página pedida, o None para llegar hasta la última.

    Returns:
        bool: True si la página entra en el rango.
    """
    if pagina_inicial is not None and numero < pagina_inicial:
        return False
    if pagina_final is not None and numero > pagina_final:
        return False
    return True


def leer_paginas(ruta, pagina_inicial=None, pagina_final=None):
    """Lee el texto de cada página del PDF dentro del rango pedido.

    Args:
        ruta: Path del PDF.
        pagina_inicial: Primera página, o None.
        pagina_final: Última página, o None.

    Returns:
        list[tuple[int, str]]: (número de página, texto) de las páginas con texto.
    """
    paginas = []
    for pagina in cargar_pdf(ruta, ruta.name):
        numero = pagina.metadata["pagina"]
        texto = pagina.page_content.strip()
        if texto and esta_en_rango(numero, pagina_inicial, pagina_final):
            paginas.append((numero, texto))
    return paginas


def leer_texto_por_paginas(ruta, pagina_inicial=None, pagina_final=None):
    """Lee el texto del PDF marcando dónde empieza cada página.

    Args:
        ruta: Path del PDF.
        pagina_inicial: Primera página, o None.
        pagina_final: Última página, o None.

    Returns:
        str: Texto con marcas "[Página n]"; vacío si no hay texto digital.
    """
    partes = []
    for numero, texto in leer_paginas(ruta, pagina_inicial, pagina_final):
        partes.append(f"[Página {numero}]\n{texto}")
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
