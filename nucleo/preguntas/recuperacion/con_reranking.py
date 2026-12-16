"""Recuperación en dos etapas: candidatos de la búsqueda híbrida, reordenados por un reranker."""

from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_core.documents import BaseDocumentCompressor
from langchain_core.retrievers import BaseRetriever

from nucleo.preguntas.recuperacion.filtro_relevancia import filtrar_por_umbral
from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado, desde_documentos


class RecuperadorConReranking:
    """Etapa 1 (candidatos) + etapa 2 (reranker), y luego el filtro por umbral.

    El reranker solo recibe los candidatos de la etapa 1, nunca el documento
    completo, para mantener bajo el costo.
    """

    def __init__(self, busqueda: BaseRetriever, reranker: BaseDocumentCompressor, umbral: float) -> None:
        """Une la búsqueda de candidatos y el reranker.

        Args:
            busqueda: Retriever de la etapa 1, sin filtros (crear_busqueda_hibrida con umbral None).
            reranker: Compresor que reordena y anota los candidatos (relevance_score).
            umbral: Nota mínima para entregar un fragmento al modelo.
        """
        self.dos_etapas = ContextualCompressionRetriever(base_retriever=busqueda, base_compressor=reranker)
        self.umbral = umbral

    def recuperar(self, pregunta: str) -> list[FragmentoRecuperado]:
        """Busca candidatos, los reordena y conserva los que superan el umbral.

        Args:
            pregunta: Consulta del agente.

        Returns:
            list[FragmentoRecuperado]: Fragmentos aprobados con su nota; vacía si ninguno
                alcanza el umbral.

        Raises:
            voyageai.error.VoyageError: Si falla el reranker de Voyage (por ejemplo, por límite).
        """
        reordenados = desde_documentos(self.dos_etapas.invoke(pregunta))
        return filtrar_por_umbral(reordenados, self.umbral)
