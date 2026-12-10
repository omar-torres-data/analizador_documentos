"""Ficha técnica de un PDF: combina metadatos, patrones del texto y Claude."""

from pydantic import BaseModel, Field

from configuracion.ficha_tecnica import (
    MAXIMO_ENLACES,
    MAXIMO_REFERENCIAS,
    SEPARADOR_LISTAS,
    TIPOS_DOCUMENTO,
    TOKENS_FICHA,
)
from nucleo.documentos.lector_pdf import cargar_pdf, es_pdf_escaneado
from nucleo.ficha.metadatos_pdf import leer_metadatos
from nucleo.ficha.muestra import extraer_muestra
from nucleo.ficha.patrones import buscar_dois, buscar_enlaces, buscar_isbn_issn, sin_repetidos
from nucleo.ia.modelos import crear_modelo


class FichaTecnica(BaseModel):
    """Datos bibliográficos que el modelo extrae del texto."""

    titulo: str = Field(description="Título completo del documento.")
    autores: list[str] = Field(description="Autores en el orden en que aparecen. Vacío si no hay.")
    fecha_publicacion: str = Field(description="AAAA-MM-DD, AAAA-MM o AAAA. Vacío si no aparece.")
    tipo_documento: str = Field(description=f"Uno de: {', '.join(TIPOS_DOCUMENTO)}.")
    idioma: str = Field(description="Idioma principal del documento, en español (por ejemplo, Inglés).")
    revista_o_editorial: str = Field(description="Revista, editorial o congreso. Vacío si no aparece.")
    volumen_numero: str = Field(description="Volumen y número, por ejemplo 12(3). Vacío si no aplica.")
    doi: str = Field(description="DOI del propio documento (no de sus referencias). Vacío si no aparece.")
    isbn_issn: str = Field(description="ISBN o ISSN del documento. Vacío si no aparece.")
    institucion: str = Field(description="Universidad, entidad o empresa responsable. Vacío si no aparece.")
    palabras_clave: list[str] = Field(description="Palabras clave declaradas o, si no hay, 3 a 6 deducidas.")
    resumen: str = Field(description="Resumen de 2 o 3 oraciones en español.")
    referencias: list[str] = Field(
        description=f"Referencias bibliográficas citadas, tal como aparecen (máximo {MAXIMO_REFERENCIAS})."
    )


def unir_texto(paginas):
    """Une el texto de varias páginas.

    Args:
        paginas: Lista de Document.

    Returns:
        str: Texto unido con saltos de línea.
    """
    textos = []
    for pagina in paginas:
        textos.append(pagina.page_content)
    return "\n".join(textos)


def construir_prompt(nombre_archivo, muestra):
    """Instrucciones para extraer la ficha técnica.

    Args:
        nombre_archivo: Nombre del PDF.
        muestra: Primeras y últimas páginas del documento.

    Returns:
        str: Prompt para el modelo.
    """
    return (
        f"Extrae la ficha bibliográfica del documento «{nombre_archivo}». Usa solo lo que "
        "aparece en el texto; deja vacío lo que no aparezca, no inventes. Las referencias "
        "suelen estar en las últimas páginas.\n\n"
        f"<documento>\n{muestra}\n</documento>"
    )


def ficha_vacia(nombre_archivo, paginas, observaciones):
    """Ficha con solo los datos básicos, cuando no se puede analizar el texto.

    Args:
        nombre_archivo: Nombre del PDF.
        paginas: Número de páginas.
        observaciones: Motivo por el que la ficha está incompleta.

    Returns:
        dict: Ficha con campos vacíos.
    """
    return {
        "archivo": nombre_archivo, "titulo": "", "autores": "", "fecha_publicacion": "",
        "tipo_documento": "", "idioma": "", "revista_o_editorial": "", "volumen_numero": "",
        "doi": "", "isbn_issn": "", "institucion": "", "palabras_clave": "", "paginas": paginas,
        "numero_referencias": 0, "resumen": "", "observaciones": observaciones,
        "referencias": [], "enlaces": [],
    }


def completar_con_respaldo(ficha, metadatos, texto_completo, texto_inicial):
    """Completa los campos vacíos con los metadatos del PDF y los patrones del texto.

    Args:
        ficha: FichaTecnica devuelta por el modelo.
        metadatos: Resultado de leer_metadatos.
        texto_completo: Todo el texto del PDF.
        texto_inicial: Texto de las primeras páginas (donde suele estar el DOI propio).

    Returns:
        dict: Valores finales de titulo, autores, fecha, doi e isbn_issn.
    """
    autores = ficha.autores or ([metadatos["autor"]] if metadatos["autor"] else [])
    dois_iniciales = buscar_dois(texto_inicial, 1)
    return {
        "titulo": ficha.titulo.strip() or metadatos["titulo"],
        "autores": SEPARADOR_LISTAS.join(autores),
        "fecha_publicacion": ficha.fecha_publicacion.strip() or metadatos["fecha"],
        "doi": ficha.doi.strip() or (dois_iniciales[0] if dois_iniciales else ""),
        "isbn_issn": ficha.isbn_issn.strip() or buscar_isbn_issn(texto_completo),
    }


def extraer_ficha(ruta, nombre_modelo):
    """Extrae la ficha técnica de un PDF.

    Args:
        ruta: Path del PDF.
        nombre_modelo: Identificador del modelo de Claude.

    Returns:
        dict: Columnas de la matriz más las listas referencias y enlaces.

    Raises:
        anthropic.APIError: Si falla la llamada al modelo.
    """
    metadatos = leer_metadatos(ruta)
    paginas = cargar_pdf(ruta, ruta.name)
    if es_pdf_escaneado(paginas):
        return ficha_vacia(ruta.name, metadatos["paginas"], "Sin texto digital (parece escaneado).")

    texto_completo = unir_texto(paginas)
    texto_inicial = unir_texto(paginas[:2])
    modelo = crear_modelo(nombre_modelo, TOKENS_FICHA).with_structured_output(FichaTecnica, method="json_schema")
    ficha = modelo.invoke(construir_prompt(ruta.name, extraer_muestra(paginas)))

    referencias = sin_repetidos(ficha.referencias, MAXIMO_REFERENCIAS)
    resultado = ficha_vacia(ruta.name, metadatos["paginas"], "")
    resultado.update(completar_con_respaldo(ficha, metadatos, texto_completo, texto_inicial))
    resultado.update({
        "tipo_documento": ficha.tipo_documento.strip(),
        "idioma": ficha.idioma.strip(),
        "revista_o_editorial": ficha.revista_o_editorial.strip(),
        "volumen_numero": ficha.volumen_numero.strip(),
        "institucion": ficha.institucion.strip(),
        "palabras_clave": SEPARADOR_LISTAS.join(ficha.palabras_clave),
        "numero_referencias": len(referencias),
        "resumen": ficha.resumen.strip(),
        "referencias": referencias,
        "enlaces": buscar_enlaces(texto_completo, MAXIMO_ENLACES),
    })
    return resultado
