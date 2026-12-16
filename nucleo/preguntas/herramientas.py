"""Herramienta de búsqueda en los documentos elegidos."""

from langchain_core.tools import BaseTool, tool

from nucleo.preguntas.recuperacion.base import Recuperador
from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado

SIN_RESULTADOS = (
    "SIN_RESULTADOS_RELEVANTES: ningún fragmento de los documentos se relaciona "
    "lo suficiente con la consulta."
)


def armar_contexto(fragmentos: list[FragmentoRecuperado]) -> str:
    """Une los fragmentos, cada uno con su fuente y su página.

    Args:
        fragmentos: Fragmentos recuperados.

    Returns:
        str: Bloques con el formato "[fuente, página N]\\ntexto" separados por una línea vacía.
    """
    partes = []
    for fragmento in fragmentos:
        partes.append(f"[{fragmento.fuente}, página {fragmento.pagina}]\n{fragmento.texto}")
    return "\n\n".join(partes)


def describir_fuentes(fragmentos: list[FragmentoRecuperado]) -> list[dict]:
    """Datos de cada fragmento para la interfaz: fuente, página y nota.

    Args:
        fragmentos: Fragmentos recuperados.

    Returns:
        list[dict]: Un diccionario por fragmento, en orden de relevancia.
    """
    fuentes = []
    for fragmento in fragmentos:
        fuentes.append({"fuente": fragmento.fuente, "pagina": fragmento.pagina, "nota": fragmento.nota})
    return fuentes


def describir_documentos(documentos: list[dict]) -> str:
    """Resume los documentos disponibles para la descripción de la herramienta.

    Args:
        documentos: Lista de diccionarios con las claves fuente y temas.

    Returns:
        str: Una línea por documento con sus temas.
    """
    lineas = []
    for documento in documentos:
        lineas.append(f"- {documento['fuente']}: {documento['temas']}")
    return "\n".join(lineas)


def crear_herramienta(recuperador: Recuperador, documentos: list[dict]) -> BaseTool:
    """Crea la herramienta buscar_documentos conectada a un recuperador.

    La herramienta no sabe cómo se recupera (búsqueda híbrida, reranker, umbral):
    solo pide fragmentos. Devuelve el texto para el modelo y, como artefacto, la
    lista de páginas consultadas para la interfaz.

    Args:
        recuperador: Estrategia de recuperación (cualquier implementación de Recuperador).
        documentos: Perfiles de los documentos elegidos (fuente y temas).

    Returns:
        BaseTool: Herramienta lista para el agente.
    """
    descripcion = (
        "Busca en los documentos cargados por el usuario los fragmentos más relacionados "
        "con la consulta y los devuelve con su fuente y página. Úsala solo para preguntas "
        "sobre estos temas:\n"
        f"{describir_documentos(documentos)}\n\n"
        "Args:\n"
        "    consulta: Tema o pregunta a buscar, redactada de forma autocontenida."
    )

    @tool(description=descripcion, response_format="content_and_artifact")
    def buscar_documentos(consulta: str):
        """Busca fragmentos relevantes en los documentos elegidos."""
        fragmentos = recuperador.recuperar(consulta)
        if not fragmentos:
            return SIN_RESULTADOS, []
        return armar_contexto(fragmentos), describir_fuentes(fragmentos)

    return buscar_documentos
