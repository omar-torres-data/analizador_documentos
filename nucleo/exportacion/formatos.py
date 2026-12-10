"""Formatos en los que se puede descargar un documento generado.

Para agregar un formato: escribe su función generar(titulo, datos, contenido) -> bytes
y regístrala aquí con una línea. El resto del código no cambia.
"""

from collections.abc import Callable
from dataclasses import dataclass

from nucleo.exportacion.pdf_documento import generar_pdf_documento
from nucleo.exportacion.word import generar_word


@dataclass(frozen=True)
class FormatoDocumento:
    """Un formato de descarga y la función que lo genera."""

    nombre: str
    extension: str
    mime: str
    icono: str
    generar: Callable[[str, str, str], bytes]


FORMATOS_DOCUMENTO = {
    "pdf": FormatoDocumento(
        "PDF", "pdf", "application/pdf", ":material/picture_as_pdf:", generar_pdf_documento
    ),
    "word": FormatoDocumento(
        "Word",
        "docx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ":material/description:",
        generar_word,
    ),
}


def exportar_documento(formato, titulo, datos, contenido):
    """Genera el archivo de un documento en el formato pedido.

    Args:
        formato: Clave de FORMATOS_DOCUMENTO ("pdf" o "word").
        titulo: Título visible.
        datos: Línea de datos bajo el título.
        contenido: Texto en Markdown.

    Returns:
        bytes: Contenido del archivo.
    """
    return FORMATOS_DOCUMENTO[formato].generar(titulo, datos, contenido)
