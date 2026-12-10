"""Identificadores y enlaces que se reconocen en el texto con expresiones regulares."""

import re

PATRON_DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"<>,;]+", re.IGNORECASE)
PATRON_ISBN = re.compile(r"\bISBN(?:-1[03])?:?\s*((?:97[89][- ]?)?\d{1,5}[- ]?\d+[- ]?\d+[- ]?[\dX])", re.IGNORECASE)
PATRON_ISSN = re.compile(r"\bISSN:?\s*(\d{4}-\d{3}[\dX])", re.IGNORECASE)
PATRON_ENLACE = re.compile(r"https?://[^\s\"<>)\]]+", re.IGNORECASE)
SIGNOS_FINALES = ".,;:)]}'"


def limpiar(valor):
    """Quita la puntuación que suele quedar pegada al final.

    Args:
        valor: Texto encontrado.

    Returns:
        str: Texto sin signos finales.
    """
    return valor.rstrip(SIGNOS_FINALES)


def sin_repetidos(valores, maximo):
    """Quita repetidos conservando el orden.

    Args:
        valores: Lista de textos.
        maximo: Cantidad máxima a devolver.

    Returns:
        list[str]: Valores únicos.
    """
    unicos = []
    for valor in valores:
        if valor and valor not in unicos:
            unicos.append(valor)
    return unicos[:maximo]


def buscar_dois(texto, maximo=50):
    """DOI que aparecen en el texto.

    Args:
        texto: Texto del documento.
        maximo: Cantidad máxima.

    Returns:
        list[str]: DOI encontrados, en orden de aparición.
    """
    encontrados = []
    for coincidencia in PATRON_DOI.findall(texto):
        encontrados.append(limpiar(coincidencia))
    return sin_repetidos(encontrados, maximo)


def buscar_isbn_issn(texto):
    """Primer ISBN o ISSN que aparece en el texto.

    Args:
        texto: Texto del documento.

    Returns:
        str: "ISBN ..." o "ISSN ...", o cadena vacía.
    """
    isbn = PATRON_ISBN.search(texto)
    if isbn:
        return f"ISBN {isbn.group(1).strip()}"
    issn = PATRON_ISSN.search(texto)
    if issn:
        return f"ISSN {issn.group(1)}"
    return ""


def buscar_enlaces(texto, maximo):
    """Enlaces web que aparecen en el texto.

    Args:
        texto: Texto del documento.
        maximo: Cantidad máxima.

    Returns:
        list[str]: Enlaces encontrados, sin repetidos.
    """
    encontrados = []
    for coincidencia in PATRON_ENLACE.findall(texto):
        encontrados.append(limpiar(coincidencia))
    return sin_repetidos(encontrados, maximo)
