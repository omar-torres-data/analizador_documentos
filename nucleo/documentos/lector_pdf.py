"""Lectura de archivos PDF con pypdf."""

from langchain_core.documents import Document
from pypdf import PdfReader

from configuracion.parametros import MINIMO_CARACTERES_TEXTO


def cargar_pdf(origen, fuente):
    """Lee un PDF y devuelve un Document por cada página con texto digital.

    Args:
        origen: Ruta del archivo o flujo binario (por ejemplo, io.BytesIO) del PDF.
        fuente: Nombre del archivo que se guardará en la metadata de cada página.

    Returns:
        list[Document]: Un Document por página con texto, con metadata
            {"fuente": nombre del archivo, "pagina": número de página desde 1}.
    """
    lector = PdfReader(origen)
    documentos = []
    numero = 1
    for pagina in lector.pages:
        texto = pagina.extract_text() or ""
        if texto.strip():
            documentos.append(
                Document(
                    page_content=texto,
                    metadata={"fuente": fuente, "pagina": numero},
                )
            )
        numero = numero + 1
    return documentos


def contar_paginas(origen):
    """Cuenta las páginas totales de un PDF, tengan texto o no.

    Args:
        origen: Ruta del archivo o flujo binario del PDF.

    Returns:
        int: Número de páginas del PDF.
    """
    lector = PdfReader(origen)
    return len(lector.pages)


def es_pdf_escaneado(documentos):
    """Determina si un PDF carece de texto digital (por ejemplo, si es escaneado).

    Args:
        documentos: Páginas devueltas por cargar_pdf.

    Returns:
        bool: True si el texto extraído es insuficiente para indexar el documento.
    """
    total_caracteres = 0
    for documento in documentos:
        total_caracteres = total_caracteres + len(documento.page_content.strip())
    return total_caracteres < MINIMO_CARACTERES_TEXTO
