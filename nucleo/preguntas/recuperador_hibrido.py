"""Búsqueda híbrida: BM25 (palabras) + búsqueda semántica (Chroma), fusionadas con RRF."""

from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from configuracion.parametros import K_FRAGMENTOS, PESO_BM25, PESO_SEMANTICO
from nucleo.preguntas.preprocesamiento import obtener_palabras_clave, preprocesar_texto


def leer_fragmentos(cliente, nombre_coleccion):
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


def crear_bm25(fragmentos):
    """Crea el índice BM25 de un documento.

    Args:
        fragmentos: Fragmentos del documento (leer_fragmentos).

    Returns:
        BM25Retriever: Recuperador por palabras que devuelve K_FRAGMENTOS fragmentos.
    """
    return BM25Retriever.from_documents(fragmentos, preprocess_func=preprocesar_texto, k=K_FRAGMENTOS)


def comparte_palabra_clave(fragmento, palabras_consulta):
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
    consulta; el filtro permite responder "no está en el documento".
    """

    bm25: BM25Retriever

    def _get_relevant_documents(self, query, *, run_manager: CallbackManagerForRetrieverRun):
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


def crear_recuperador_hibrido(base, bm25, umbral):
    """Combina la búsqueda semántica y BM25 con fusión por rango recíproco (RRF).

    Args:
        base: Base vectorial (Chroma) del documento.
        bm25: Índice BM25 del mismo documento.
        umbral: Similitud mínima del modo de vectorización en uso.

    Returns:
        EnsembleRetriever: Recuperador híbrido.
    """
    semantico = base.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"k": K_FRAGMENTOS, "score_threshold": umbral},
    )
    return EnsembleRetriever(
        retrievers=[semantico, RecuperadorBM25Filtrado(bm25=bm25)],
        weights=[PESO_SEMANTICO, PESO_BM25],
    )


def recuperar(recuperadores, consulta):
    """Busca en los documentos elegidos y se queda con los K_FRAGMENTOS mejores.

    Args:
        recuperadores: Un recuperador híbrido por documento elegido.
        consulta: Consulta del agente.

    Returns:
        list[Document]: Como máximo K_FRAGMENTOS fragmentos, del más al menos relevante.
    """
    encontrados = []
    for recuperador in recuperadores:
        encontrados.extend(recuperador.invoke(consulta))
    return encontrados[:K_FRAGMENTOS]
