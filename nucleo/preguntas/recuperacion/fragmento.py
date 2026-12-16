"""Fragmento recuperado: el dato que intercambian los recuperadores y la herramienta del agente."""

from dataclasses import dataclass

from langchain_core.documents import Document

# Clave con la que los rerankers de LangChain guardan su nota en la metadata.
CLAVE_NOTA_RERANKER = "relevance_score"


@dataclass(frozen=True)
class FragmentoRecuperado:
    """Fragmento de un documento con su fuente, su página y, si existe, su nota.

    Attributes:
        texto: Contenido del fragmento.
        fuente: Nombre del archivo PDF.
        pagina: Página del PDF donde está el fragmento.
        nota: Nota de relevancia del reranker (de 0 a 1), o None sin reranker.
    """

    texto: str
    fuente: str
    pagina: int
    nota: float | None = None


def desde_documento(documento: Document) -> FragmentoRecuperado:
    """Convierte un Document de LangChain en un FragmentoRecuperado.

    Args:
        documento: Fragmento devuelto por un retriever de LangChain.

    Returns:
        FragmentoRecuperado: Mismo contenido, sin depender de LangChain.
    """
    nota = documento.metadata.get(CLAVE_NOTA_RERANKER)
    return FragmentoRecuperado(
        texto=documento.page_content,
        fuente=documento.metadata["fuente"],
        pagina=documento.metadata["pagina"],
        nota=None if nota is None else float(nota),
    )


def desde_documentos(documentos: list[Document]) -> list[FragmentoRecuperado]:
    """Convierte una lista de Document en fragmentos, conservando el orden.

    Args:
        documentos: Fragmentos devueltos por un retriever de LangChain.

    Returns:
        list[FragmentoRecuperado]: Fragmentos en el mismo orden.
    """
    fragmentos = []
    for documento in documentos:
        fragmentos.append(desde_documento(documento))
    return fragmentos
