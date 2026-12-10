"""Herramienta de búsqueda en los documentos elegidos."""

from langchain_core.tools import tool

from configuracion.parametros import K_FRAGMENTOS

SIN_RESULTADOS = (
    "SIN_RESULTADOS_RELEVANTES: ningún fragmento de los documentos se relaciona "
    "lo suficiente con la consulta."
)


def armar_contexto(fragmentos):
    """Une los fragmentos, cada uno con su fuente y su página.

    Args:
        fragmentos: Lista de Document encontrados.

    Returns:
        str: Bloques con el formato "[fuente, página N]\\ntexto" separados por una línea vacía.
    """
    partes = []
    for fragmento in fragmentos:
        fuente = fragmento.metadata["fuente"]
        pagina = fragmento.metadata["pagina"]
        partes.append(f"[{fuente}, página {pagina}]\n{fragmento.page_content}")
    return "\n\n".join(partes)


def obtener_puntaje(par):
    """Devuelve el puntaje de un par (fragmento, puntaje), para ordenar.

    Args:
        par: Tupla (Document, similitud).

    Returns:
        float: Similitud del fragmento.
    """
    return par[1]


def describir_documentos(documentos):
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


def crear_herramienta(bases, documentos, umbral):
    """Crea la herramienta buscar_documentos conectada a las bases elegidas.

    La herramienta busca los K_FRAGMENTOS fragmentos más similares en cada base,
    descarta los que no superan el umbral y se queda con los
    K_FRAGMENTOS mejores en total. Devuelve el texto para el modelo y, como
    artefacto, la lista de páginas consultadas para la interfaz.

    Args:
        bases: Lista de bases vectoriales (Chroma), una por documento elegido.
        documentos: Perfiles de los documentos elegidos (fuente y temas).
        umbral: Similitud mínima del modo de vectorización en uso.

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
        candidatos = []
        for base in bases:
            resultados = base.similarity_search_with_relevance_scores(consulta, k=K_FRAGMENTOS)
            for fragmento, puntaje in resultados:
                if puntaje >= umbral:
                    candidatos.append((fragmento, puntaje))

        if not candidatos:
            return SIN_RESULTADOS, []

        candidatos.sort(key=obtener_puntaje, reverse=True)
        mejores = []
        fuentes = []
        for fragmento, puntaje in candidatos[:K_FRAGMENTOS]:
            mejores.append(fragmento)
            fuentes.append(
                {"fuente": fragmento.metadata["fuente"], "pagina": fragmento.metadata["pagina"]}
            )
        return armar_contexto(mejores), fuentes

    return buscar_documentos
