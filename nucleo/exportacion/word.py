"""Documento de Word (.docx) a partir de texto en Markdown."""

import io
import re

from docx import Document
from docx.shared import Pt, RGBColor

COLOR_GRIS = RGBColor(0x6B, 0x6B, 0x6B)
PATRON_TITULO = re.compile(r"^(#{1,6})\s+(.*)$")
PATRON_VINETA = re.compile(r"^\s*[-*+]\s+(.*)$")
PATRON_NUMERADA = re.compile(r"^\s*\d+[.)]\s+(.*)$")
# Separa el texto en trozos: **negrita**, *cursiva* o texto normal.
PATRON_EN_LINEA = re.compile(r"(\*\*[^*]+\*\*|\*[^*\n]+\*)")


def agregar_texto_con_formato(parrafo, texto):
    """Agrega texto a un párrafo respetando **negrita** y *cursiva*.

    Args:
        parrafo: Párrafo de python-docx.
        texto: Línea con marcas de Markdown en línea.
    """
    for trozo in PATRON_EN_LINEA.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**") and trozo.endswith("**"):
            parrafo.add_run(trozo[2:-2]).bold = True
        elif trozo.startswith("*") and trozo.endswith("*") and len(trozo) > 2:
            parrafo.add_run(trozo[1:-1]).italic = True
        else:
            parrafo.add_run(trozo)


def escribir_linea(documento, linea):
    """Convierte una línea de Markdown en el párrafo de Word que corresponde.

    Args:
        documento: Document de python-docx.
        linea: Línea de Markdown sin el salto de línea.
    """
    titulo = PATRON_TITULO.match(linea)
    vineta = PATRON_VINETA.match(linea)
    numerada = PATRON_NUMERADA.match(linea)
    if titulo:
        # En Word, el título principal ya está en la portada: los # pasan a nivel 1 o más.
        nivel = min(len(titulo.group(1)), 3)
        documento.add_heading(titulo.group(2).strip(), level=nivel)
    elif vineta:
        agregar_texto_con_formato(documento.add_paragraph(style="List Bullet"), vineta.group(1))
    elif numerada:
        agregar_texto_con_formato(documento.add_paragraph(style="List Number"), numerada.group(1))
    else:
        agregar_texto_con_formato(documento.add_paragraph(), linea.strip())


def generar_word(titulo, datos, contenido):
    """Genera un documento de Word con título, línea de datos y contenido en Markdown.

    Args:
        titulo: Título visible del documento.
        datos: Línea con el documento de origen, idioma, fecha u otros datos.
        contenido: Texto en Markdown.

    Returns:
        bytes: Contenido del archivo .docx.
    """
    documento = Document()
    documento.styles["Normal"].font.name = "Calibri"
    documento.styles["Normal"].font.size = Pt(11)
    documento.core_properties.title = titulo

    documento.add_heading(titulo, level=0)
    linea_datos = documento.add_paragraph()
    ejecucion = linea_datos.add_run(datos)
    ejecucion.italic = True
    ejecucion.font.color.rgb = COLOR_GRIS

    for linea in contenido.splitlines():
        if linea.strip() and not linea.strip().startswith("---"):
            escribir_linea(documento, linea)

    salida = io.BytesIO()
    documento.save(salida)
    return salida.getvalue()
