"""Etapa 1: búsqueda híbrida, BM25 (palabras) + semántica (Chroma), fusionadas con RRF."""

from langchain_chroma import Chroma
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from configuracion.parametros import K_CANDIDATOS, PESO_BM25, PESO_SEMANTICO
from nucleo.preguntas.preprocesamiento import obtener_palabras_clave, preprocesar_texto
from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado, desde_documentos


def leer_fragmentos(cliente, nombre_coleccion: str) -> list[Document]:
    """Lee de Chroma los mismos fragmentos que usa la búsqueda semántica.

    Args:
        cliente: Cliente persistente de Chroma.
        nombre_coleccion: Colección del documento.

    Returns:
        list[Document]: Fragmentos con su texto y su metadata (fuente, página).
    """
    datos = cliente.get_collection(nombre_coleccion).get(include=["documents", "metadatas"])
    fragmentos = []
    for identificador, texto, metadatos in zip(datos["ids"], datos["documents"], datos["metadatas"], strict=True):
        fragmentos.append(Document(page_content=texto, metadata=dict(metadatos), id=identificador))
    return fragmentos


def crear_bm25(fragmentos: list[Document]) -> BM25Retriever:
    """Crea el índice BM25 de un documento.

    Args:
        fragmentos: Fragmentos del documento (leer_fragmentos).

    Returns:
        BM25Retriever: Recuperador por palabras que devuelve K_CANDIDATOS fragmentos.
    """
    return BM25Retriever.from_documents(fragmentos, preprocess_func=preprocesar_texto, k=K_CANDIDATOS)


def comparte_palabra_clave(fragmento: Document, palabras_consulta: set[str]) -> bool:
    """Indica si un fragmento contiene alguna palabra significativa de la consulta.

    Args:
        fragmento: Document devuelto por BM25.
        palabras_consulta: Palabras significativas de la consulta.

    Returns:
        bool: True si comparten al menos una palabra.
    """
    return not obtener_palabras_clave(fragmento.page_content).isdisjoint(palabras_consulta)


class RecuperadorBM25Filtrado(BaseRetriever):
    """Envuelve BM25 y descarta los fragmentos sin palabras en común con la consulta.

    BM25 siempre devuelve k fragmentos, aunque no tengan relación con la
    consulta; sin reranker, este filtro permite responder "no está en el documento".
    """

    bm25: BM25Retriever

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> list[Document]:
        """Busca con BM25 y conserva solo los fragmentos relacionados.

        Args:
            query: Consulta del agente.
            run_manager: Gestor de callbacks de LangChain.

        Returns:
            list[Document]: Fragmentos con al menos una palabra significativa de la consulta.
        """
        palabras_consulta = obtener_palabras_clave(query)
        relacionados = []
        for fragmento in self.bm25.invoke(query):
            if comparte_palabra_clave(fragmento, palabras_consulta):
                relacionados.append(fragmento)
        return relacionados


def crear_busqueda_semantica(base: Chroma, umbral: float | None) -> BaseRetriever:
    """Crea la parte semántica de la búsqueda híbrida.

    Args:
        base: Base vectorial (Chroma) del documento.
        umbral: Similitud mínima; None para traer siempre K_CANDIDATOS candidatos.

    Returns:
        BaseRetriever: Recuperador semántico.
    """
    if umbral is None:
        return base.as_retriever(search_kwargs={"k": K_CANDIDATOS})
    return base.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"k": K_CANDIDATOS, "score_threshold": umbral},
    )


def crear_busqueda_hibrida(base: Chroma, bm25: BM25Retriever, umbral: float | None) -> EnsembleRetriever:
    """Combina la búsqueda semántica y BM25 con fusión por rango recíproco (RRF).

    Con umbral, cada lado descarta lo no relacionado (uso sin reranker). Sin
    umbral, entrega candidatos sin filtrar para que el reranker decida.

    Args:
        base: Base vectorial (Chroma) del documento.
        bm25: Índice BM25 del mismo documento.
        umbral: Similitud mínima de la parte semántica, o None.

    Returns:
        EnsembleRetriever: Recuperador híbrido de LangChain.
    """
    por_palabras = bm25 if umbral is None else RecuperadorBM25Filtrado(bm25=bm25)
    return EnsembleRetriever(
        retrievers=[crear_busqueda_semantica(base, umbral), por_palabras],
        weights=[PESO_SEMANTICO, PESO_BM25],
    )


class RecuperadorHibrido:
    """Recuperador de una sola etapa: los primeros fragmentos de la búsqueda híbrida."""

    def __init__(self, busqueda: BaseRetriever, cantidad: int) -> None:
        """Guarda la búsqueda híbrida y cuántos fragmentos entregar.

        Args:
            busqueda: Retriever de la etapa 1 (crear_busqueda_hibrida).
            cantidad: Fragmentos que se entregan al modelo.
        """
        self.busqueda = busqueda
        self.cantidad = cantidad

    def recuperar(self, pregunta: str) -> list[FragmentoRecuperado]:
        """Busca y se queda con los primeros fragmentos de la fusión.

        Args:
            pregunta: Consulta del agente.

        Returns:
            list[FragmentoRecuperado]: Como máximo `cantidad` fragmentos.
        """
        return desde_documentos(self.busqueda.invoke(pregunta)[: self.cantidad])
