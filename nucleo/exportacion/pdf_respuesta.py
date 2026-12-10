"""Generación del PDF descargable de cada respuesta del asistente."""

from datetime import datetime

from nucleo.exportacion.pdf_base import (
    COLOR_AVISO,
    crear_pdf,
    escribir_markdown,
    escribir_parrafo,
    escribir_portada,
    escribir_titulo_seccion,
    preparar_texto,
)


def formatear_fuentes(fuentes):
    """Agrupa las páginas consultadas por archivo.

    Args:
        fuentes: Lista de {fuente, pagina}.

    Returns:
        list[str]: Una línea por archivo, por ejemplo "apuntes.pdf: páginas 2, 5".
    """
    paginas_por_archivo = {}
    for fuente in fuentes:
        if fuente["fuente"] not in paginas_por_archivo:
            paginas_por_archivo[fuente["fuente"]] = []
        paginas_por_archivo[fuente["fuente"]].append(str(fuente["pagina"]))
    lineas = []
    for archivo, paginas in paginas_por_archivo.items():
        etiqueta = "página" if len(paginas) == 1 else "páginas"
        lineas.append(f"{archivo}: {etiqueta} {', '.join(paginas)}")
    return lineas


def generar_pdf_respuesta(pregunta, respuesta, fuentes, rol, modelo, advertencia=None):
    """Genera el PDF de una respuesta del asistente.

    Args:
        pregunta: Pregunta del usuario.
        respuesta: Respuesta del asistente en Markdown.
        fuentes: Páginas consultadas (lista de {fuente, pagina}).
        rol: Nombre visible del rol activo.
        modelo: Nombre visible del modelo usado.
        advertencia: Texto de advertencia profesional, si el rol la tiene.

    Returns:
        bytes: Contenido del archivo PDF.
    """
    pdf, unicode_disponible = crear_pdf("Respuesta del asistente")
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    datos = f"Rol: {rol}   ·   Modelo: {modelo}   ·   Fecha: {fecha}"
    escribir_portada(pdf, "Respuesta del asistente", datos, unicode_disponible)

    escribir_titulo_seccion(pdf, "Pregunta", unicode_disponible)
    pdf.set_font(pdf.familia, "I", 10.5)
    pdf.multi_cell(0, 5.6, preparar_texto(pregunta, unicode_disponible), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    escribir_titulo_seccion(pdf, "Respuesta", unicode_disponible)
    escribir_markdown(pdf, respuesta, unicode_disponible)

    if fuentes:
        escribir_titulo_seccion(pdf, "Fuentes consultadas", unicode_disponible)
        for linea in formatear_fuentes(fuentes):
            escribir_parrafo(pdf, "•  " + linea, unicode_disponible, 4.0, 9.5)

    if advertencia:
        pdf.ln(4)
        pdf.set_font(pdf.familia, "B", 9)
        pdf.set_text_color(*COLOR_AVISO)
        pdf.multi_cell(0, 4.8, preparar_texto("Aviso: " + advertencia, unicode_disponible),
                       new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())
