"""Clasificación de documentos: detecta la especialidad y extrae los temas.

El perfil se calcula una sola vez, al indexar el documento, y se guarda en los
metadatos de su colección. Después lo usan el Asistente virtual (para adaptar
su enfoque y sus advertencias) y el agente (para decidir si una pregunta se
relaciona con los documentos).
"""

from pydantic import BaseModel, Field

from configuracion.parametros import CARACTERES_PARA_CLASIFICAR, PAGINAS_PARA_CLASIFICAR
from configuracion.especialidades import (
    CLAVE_GENERAL,
    describir_especialidades,
    normalizar_clave,
)

SEPARADOR_TEMAS = "; "


class PerfilDocumento(BaseModel):
    """Perfil temático de un documento, generado por el modelo."""

    especialidad: str = Field(description="Clave exacta de la especialidad más afín al documento.")
    temas: list[str] = Field(
        description="Entre 5 y 12 temas concretos que cubre el documento, en español, de 1 a 4 palabras cada uno."
    )
    resumen: str = Field(description="Una sola oración, en español, que describa el documento.")


def extraer_muestra(documentos):
    """Toma el texto de las primeras páginas para clasificar el documento.

    Args:
        documentos: Páginas del PDF (Document).

    Returns:
        str: Texto de las primeras páginas, limitado a CARACTERES_PARA_CLASIFICAR.
    """
    partes = []
    for documento in documentos[:PAGINAS_PARA_CLASIFICAR]:
        partes.append(documento.page_content)
    muestra = "\n\n".join(partes)
    return muestra[:CARACTERES_PARA_CLASIFICAR]


def construir_prompt_clasificacion(fuente, muestra):
    """Construye la instrucción para clasificar el documento.

    Args:
        fuente: Nombre del archivo.
        muestra: Texto de las primeras páginas.

    Returns:
        str: Prompt para el modelo.
    """
    return (
        "Analiza el extracto de un documento y devuelve su perfil.\n\n"
        f"Especialidades disponibles (clave: dominio):\n{describir_especialidades()}\n\n"
        "Elige en 'especialidad' la clave cuyo dominio encaje mejor con el documento; "
        f"si ninguna encaja, usa '{CLAVE_GENERAL}'.\n"
        "En 'temas' lista los temas concretos que trata el documento, útiles para decidir "
        "después si una pregunta se puede responder con él.\n\n"
        f"Archivo: {fuente}\n"
        f"<extracto>\n{muestra}\n</extracto>"
    )


def unir_temas(temas):
    """Une la lista de temas en una sola cadena (Chroma guarda texto en los metadatos).

    Args:
        temas: Lista de temas.

    Returns:
        str: Temas separados por SEPARADOR_TEMAS, sin vacíos ni repetidos.
    """
    limpios = []
    for tema in temas:
        texto = tema.strip()
        if texto and texto not in limpios:
            limpios.append(texto)
    return SEPARADOR_TEMAS.join(limpios)


def sugerir_perfil(documentos, fuente, modelo):
    """Pide al modelo la especialidad, los temas y un resumen del documento.

    Args:
        documentos: Páginas del PDF (Document).
        fuente: Nombre del archivo.
        modelo: ChatAnthropic usado para clasificar.

    Returns:
        dict: Claves especialidad, temas (texto) y resumen.

    Raises:
        anthropic.APIError: Si falla la llamada al modelo.
    """
    clasificador = modelo.with_structured_output(PerfilDocumento, method="json_schema")
    prompt = construir_prompt_clasificacion(fuente, extraer_muestra(documentos))
    perfil = clasificador.invoke(prompt)
    return {
        "especialidad": normalizar_clave(perfil.especialidad.strip()),
        "temas": unir_temas(perfil.temas),
        "resumen": perfil.resumen.strip(),
    }
