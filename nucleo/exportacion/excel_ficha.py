"""Excel de la matriz bibliográfica: una hoja de fichas, una de referencias y una de enlaces."""

import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from configuracion.ficha_tecnica import COLUMNAS_MATRIZ

COLOR_ENCABEZADO = "1F4E6E"
COLOR_TEXTO_ENCABEZADO = "FFFFFF"
COLOR_ENLACE = "1F5F8B"
ALTURA_ENCABEZADO = 30


def escribir_encabezados(hoja, encabezados):
    """Escribe la fila de títulos con color, filtros y la primera fila fija.

    Args:
        hoja: Hoja de openpyxl.
        encabezados: Lista de (texto, ancho).
    """
    relleno = PatternFill("solid", fgColor=COLOR_ENCABEZADO)
    fuente = Font(bold=True, color=COLOR_TEXTO_ENCABEZADO)
    for indice, (texto, ancho) in enumerate(encabezados, start=1):
        celda = hoja.cell(row=1, column=indice, value=texto)
        celda.fill = relleno
        celda.font = fuente
        celda.alignment = Alignment(vertical="center", wrap_text=True)
        hoja.column_dimensions[get_column_letter(indice)].width = ancho
    hoja.row_dimensions[1].height = ALTURA_ENCABEZADO
    hoja.freeze_panes = "A2"
    hoja.auto_filter.ref = f"A1:{get_column_letter(len(encabezados))}1"


def convertir_en_enlace(celda, direccion):
    """Convierte una celda en un enlace que se puede pulsar.

    Args:
        celda: Celda de openpyxl.
        direccion: URL del enlace.
    """
    celda.hyperlink = direccion
    celda.font = Font(color=COLOR_ENLACE, underline="single")


def escribir_matriz(hoja, fichas):
    """Escribe una fila por documento con las columnas de COLUMNAS_MATRIZ.

    Args:
        hoja: Hoja de openpyxl.
        fichas: Fichas técnicas.
    """
    hoja.title = "Matriz bibliográfica"
    escribir_encabezados(hoja, list(COLUMNAS_MATRIZ.values()))
    claves = list(COLUMNAS_MATRIZ)
    for fila, ficha in enumerate(fichas, start=2):
        for columna, clave in enumerate(claves, start=1):
            celda = hoja.cell(row=fila, column=columna, value=ficha.get(clave, ""))
            celda.alignment = Alignment(vertical="top", wrap_text=True)
            if clave == "doi" and ficha.get("doi"):
                convertir_en_enlace(celda, f"https://doi.org/{ficha['doi']}")


def escribir_referencias(hoja, fichas):
    """Escribe una fila por referencia citada en cada documento.

    Args:
        hoja: Hoja de openpyxl.
        fichas: Fichas técnicas.
    """
    escribir_encabezados(hoja, [("Archivo", 28), ("N.º", 6), ("Referencia", 110)])
    fila = 2
    for ficha in fichas:
        for numero, referencia in enumerate(ficha.get("referencias", []), start=1):
            hoja.cell(row=fila, column=1, value=ficha["archivo"])
            hoja.cell(row=fila, column=2, value=numero)
            celda = hoja.cell(row=fila, column=3, value=referencia)
            celda.alignment = Alignment(vertical="top", wrap_text=True)
            fila = fila + 1


def escribir_enlaces(hoja, fichas):
    """Escribe una fila por enlace encontrado en cada documento.

    Args:
        hoja: Hoja de openpyxl.
        fichas: Fichas técnicas.
    """
    escribir_encabezados(hoja, [("Archivo", 28), ("Enlace", 90)])
    fila = 2
    for ficha in fichas:
        for enlace in ficha.get("enlaces", []):
            hoja.cell(row=fila, column=1, value=ficha["archivo"])
            convertir_en_enlace(hoja.cell(row=fila, column=2, value=enlace), enlace)
            fila = fila + 1


def generar_excel_fichas(fichas):
    """Genera el libro de Excel de la matriz bibliográfica.

    Args:
        fichas: Fichas técnicas (resultado de extraer_ficha).

    Returns:
        bytes: Contenido del archivo .xlsx.
    """
    libro = Workbook()
    hoja_matriz = libro.active
    if hoja_matriz is None:
        hoja_matriz = libro.create_sheet()
    escribir_matriz(hoja_matriz, fichas)
    escribir_referencias(libro.create_sheet("Referencias"), fichas)
    escribir_enlaces(libro.create_sheet("Enlaces"), fichas)
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()
