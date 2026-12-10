"""PDF de un documento generado en Markdown (por ejemplo, un resumen)."""

from nucleo.exportacion.pdf_base import crear_pdf, escribir_markdown, escribir_portada


def generar_pdf_documento(titulo, datos, contenido):
    """Genera un PDF con título, línea de datos y contenido en Markdown.

    Args:
        titulo: Título visible del documento.
        datos: Línea con el documento de origen, idioma, fecha u otros datos.
        contenido: Texto en Markdown.

    Returns:
        bytes: Contenido del archivo PDF.
    """
    pdf, unicode_disponible = crear_pdf(titulo)
    escribir_portada(pdf, titulo, datos, unicode_disponible)
    escribir_markdown(pdf, contenido, unicode_disponible)
    return bytes(pdf.output())
