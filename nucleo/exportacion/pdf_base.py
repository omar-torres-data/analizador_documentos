"""Piezas comunes de los PDF: fuente, encabezado, pie de página y texto Markdown."""

import re
from pathlib import Path

from fpdf import FPDF

from configuracion.parametros import NOMBRE_APLICACION
from configuracion.rutas import CARPETA_FUENTES

FAMILIA_PDF = "Texto"
FAMILIA_RESPALDO = "helvetica"
COLOR_ACENTO = (30, 64, 175)
COLOR_GRIS = (100, 116, 139)
COLOR_TEXTO = (15, 23, 42)
COLOR_AVISO = (180, 83, 9)

# Familias TrueType candidatas, en orden de preferencia: estilo -> archivo.
FUENTES_SISTEMA = [
    {
        "": Path("C:/Windows/Fonts/arial.ttf"),
        "B": Path("C:/Windows/Fonts/arialbd.ttf"),
        "I": Path("C:/Windows/Fonts/ariali.ttf"),
        "BI": Path("C:/Windows/Fonts/arialbi.ttf"),
    },
    {
        "": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        "B": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        "I": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
        "BI": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
    },
    {
        "": Path("/Library/Fonts/Arial Unicode.ttf"),
        "B": Path("/Library/Fonts/Arial Unicode.ttf"),
        "I": Path("/Library/Fonts/Arial Unicode.ttf"),
        "BI": Path("/Library/Fonts/Arial Unicode.ttf"),
    },
]

PATRON_CURSIVA = re.compile(r"(?<![*\w])\*(?!\*)([^*\n]+?)(?<!\*)\*(?![*\w])")
PATRON_CODIGO_EN_LINEA = re.compile(r"`([^`]+)`")
PATRON_VINETA = re.compile(r"^\s*[-*+]\s+(.*)$")
PATRON_NUMERADA = re.compile(r"^\s*(\d+[.)])\s+(.*)$")
PATRON_TITULO = re.compile(r"^(#{1,6})\s+(.*)$")
PATRON_SEPARADOR_TABLA = re.compile(r"^\s*\|?\s*:?-{3,}")


def buscar_familia_en_proyecto():
    """Busca una familia TrueType en recursos/fuentes (archivos *-Regular.ttf, *-Bold.ttf...).

    Returns:
        dict | None: Estilo -> ruta, o None si no hay una familia completa.
    """
    if not CARPETA_FUENTES.exists():
        return None
    for regular in sorted(CARPETA_FUENTES.glob("*-Regular.ttf")):
        base = regular.name[: -len("-Regular.ttf")]
        familia = {
            "": regular,
            "B": CARPETA_FUENTES / f"{base}-Bold.ttf",
            "I": CARPETA_FUENTES / f"{base}-Italic.ttf",
            "BI": CARPETA_FUENTES / f"{base}-BoldItalic.ttf",
        }
        if familia_completa(familia):
            return familia
    return None


def familia_completa(familia):
    """Indica si existen los cuatro archivos de una familia de fuentes.

    Args:
        familia: Diccionario estilo -> ruta.

    Returns:
        bool: True si existen todos los archivos.
    """
    for ruta in familia.values():
        if not ruta.exists():
            return False
    return True


def registrar_fuente(pdf):
    """Registra una fuente Unicode en el PDF; si no encuentra ninguna, usa Helvetica.

    Args:
        pdf: Documento FPDF.

    Returns:
        bool: True si se registró una fuente Unicode; False si se usa la de respaldo.
    """
    familia = buscar_familia_en_proyecto()
    if familia is None:
        for candidata in FUENTES_SISTEMA:
            if familia_completa(candidata):
                familia = candidata
                break
    if familia is None:
        return False
    for estilo, ruta in familia.items():
        pdf.add_font(FAMILIA_PDF, estilo, str(ruta))
    return True


class DocumentoPdf(FPDF):
    """PDF con encabezado y pie de página propios de la aplicación."""

    familia = FAMILIA_RESPALDO

    def header(self):
        """Dibuja el encabezado con el nombre de la aplicación y una línea de acento."""
        self.set_font(self.familia, "B", 9)
        self.set_text_color(*COLOR_ACENTO)
        self.cell(0, 6, NOMBRE_APLICACION, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*COLOR_ACENTO)
        self.set_line_width(0.6)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(6)

    def footer(self):
        """Dibuja el número de página centrado al pie."""
        self.set_y(-14)
        self.set_font(self.familia, "", 8)
        self.set_text_color(*COLOR_GRIS)
        self.cell(0, 8, f"Página {self.page_no()} de {{nb}}", align="C")


def preparar_texto(texto, unicode_disponible):
    """Adapta el texto a la fuente disponible.

    Args:
        texto: Texto a escribir.
        unicode_disponible: Si hay una fuente Unicode registrada.

    Returns:
        str: El mismo texto, o su versión latin-1 si solo hay Helvetica.
    """
    if unicode_disponible:
        return texto
    return texto.encode("latin-1", "replace").decode("latin-1")


def convertir_markdown_en_linea(texto):
    """Convierte el Markdown en línea al subconjunto que entiende fpdf2.

    fpdf2 usa **negrita**, __cursiva__ y --subrayado--. Se convierten las
    cursivas con un asterisco y se quitan las comillas invertidas del código.

    Args:
        texto: Línea de texto en Markdown.

    Returns:
        str: Línea compatible con multi_cell(markdown=True).
    """
    resultado = texto.replace("--", "–")
    resultado = PATRON_CODIGO_EN_LINEA.sub(r"\1", resultado)
    resultado = PATRON_CURSIVA.sub(r"__\1__", resultado)
    return resultado


def escribir_titulo_seccion(pdf, titulo, unicode_disponible):
    """Escribe el título de una sección del PDF.

    Args:
        pdf: Documento FPDF.
        titulo: Texto del título.
        unicode_disponible: Si hay una fuente Unicode registrada.
    """
    pdf.ln(2)
    pdf.set_font(pdf.familia, "B", 12)
    pdf.set_text_color(*COLOR_ACENTO)
    pdf.cell(0, 8, preparar_texto(titulo, unicode_disponible), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*COLOR_TEXTO)


def escribir_parrafo(pdf, texto, unicode_disponible, sangria=0.0, tamano=10.5):
    """Escribe un párrafo con Markdown en línea.

    Args:
        pdf: Documento FPDF.
        texto: Texto del párrafo.
        unicode_disponible: Si hay una fuente Unicode registrada.
        sangria: Sangría izquierda en milímetros.
        tamano: Tamaño de la fuente.
    """
    pdf.set_font(pdf.familia, "", tamano)
    pdf.set_x(pdf.l_margin + sangria)
    ancho = pdf.w - pdf.l_margin - pdf.r_margin - sangria
    contenido = preparar_texto(convertir_markdown_en_linea(texto), unicode_disponible)
    pdf.multi_cell(ancho, 5.6, contenido, markdown=True, new_x="LMARGIN", new_y="NEXT")


def escribir_codigo(pdf, linea, unicode_disponible):
    """Escribe una línea de un bloque de código, sin interpretar Markdown.

    Args:
        pdf: Documento FPDF.
        linea: Línea de código.
        unicode_disponible: Si hay una fuente Unicode registrada.
    """
    pdf.set_font(pdf.familia, "", 9)
    pdf.set_fill_color(238, 242, 247)
    pdf.set_x(pdf.l_margin + 3)
    ancho = pdf.w - pdf.l_margin - pdf.r_margin - 3
    pdf.multi_cell(ancho, 4.8, preparar_texto(linea or " ", unicode_disponible), fill=True,
                   new_x="LMARGIN", new_y="NEXT")


def escribir_markdown(pdf, texto, unicode_disponible):
    """Escribe una respuesta en Markdown: títulos, listas, código y párrafos.

    Args:
        pdf: Documento FPDF.
        texto: Respuesta del asistente en Markdown.
        unicode_disponible: Si hay una fuente Unicode registrada.
    """
    en_codigo = False
    for linea in texto.splitlines():
        if linea.strip().startswith("```"):
            en_codigo = not en_codigo
            pdf.ln(1)
            continue
        if en_codigo:
            escribir_codigo(pdf, linea, unicode_disponible)
            continue
        if not linea.strip():
            pdf.ln(2.5)
            continue
        if PATRON_SEPARADOR_TABLA.match(linea):
            continue

        coincidencia = PATRON_TITULO.match(linea)
        if coincidencia:
            nivel = len(coincidencia.group(1))
            pdf.ln(1.5)
            pdf.set_font(pdf.familia, "B", max(14 - nivel, 10.5))
            titulo = coincidencia.group(2).replace("**", "")
            pdf.multi_cell(0, 6.5, preparar_texto(titulo, unicode_disponible),
                           new_x="LMARGIN", new_y="NEXT")
            continue

        coincidencia = PATRON_VINETA.match(linea)
        if coincidencia:
            sangria = 4.0 + (len(linea) - len(linea.lstrip())) * 1.5
            escribir_parrafo(pdf, "•  " + coincidencia.group(1), unicode_disponible, sangria)
            continue

        coincidencia = PATRON_NUMERADA.match(linea)
        if coincidencia:
            texto_item = coincidencia.group(1) + "  " + coincidencia.group(2)
            escribir_parrafo(pdf, texto_item, unicode_disponible, 4.0)
            continue

        escribir_parrafo(pdf, linea.strip(), unicode_disponible)


def crear_pdf(titulo):
    """Crea un PDF A4 con márgenes, fuente y metadatos de la aplicación.

    Args:
        titulo: Título del documento (metadatos del archivo).

    Returns:
        tuple[DocumentoPdf, bool]: El PDF con una página y si la fuente admite Unicode.
    """
    pdf = DocumentoPdf(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(auto=True, margin=18)
    unicode_disponible = registrar_fuente(pdf)
    if unicode_disponible:
        pdf.familia = FAMILIA_PDF
    pdf.set_title(titulo)
    pdf.set_author(NOMBRE_APLICACION)
    pdf.add_page()
    return pdf, unicode_disponible


def escribir_portada(pdf, titulo, datos, unicode_disponible):
    """Escribe el título grande y la línea de datos en gris.

    Args:
        pdf: DocumentoPdf.
        titulo: Título visible.
        datos: Línea con fecha, modelo u otros datos.
        unicode_disponible: Si la fuente admite Unicode.
    """
    pdf.set_font(pdf.familia, "B", 18)
    pdf.set_text_color(*COLOR_TEXTO)
    pdf.multi_cell(0, 9, preparar_texto(titulo, unicode_disponible), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(pdf.familia, "", 9.5)
    pdf.set_text_color(*COLOR_GRIS)
    pdf.multi_cell(0, 5, preparar_texto(datos, unicode_disponible), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*COLOR_TEXTO)
    pdf.ln(3)
