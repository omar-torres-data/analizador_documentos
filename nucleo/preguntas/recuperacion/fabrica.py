"""Fábrica de recuperadores: elige la estrategia según la configuración e inyecta sus piezas."""

from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever

from configuracion.parametros import (
    K_FINAL,
    MODELO_RERANKER,
    PROVEEDOR_RERANKER,
    UMBRAL_RELEVANCIA,
    USAR_RERANKER,
)
from nucleo.preguntas.recuperacion.base import Recuperador
from nucleo.preguntas.recuperacion.con_reranking import RecuperadorConReranking
from nucleo.preguntas.recuperacion.hibrido import RecuperadorHibrido, crear_busqueda_hibrida
from nucleo.preguntas.recuperacion.rerankers import crear_reranker, reranker_disponible


def reranker_activo() -> bool:
    """Indica si se usará el reranker: activado en la configuración y disponible.

    Returns:
        bool: True si USAR_RERANKER está activo y el proveedor tiene lo que necesita.
    """
    return USAR_RERANKER and reranker_disponible(PROVEEDOR_RERANKER)


def crear_recuperador(base: Chroma, bm25: BM25Retriever, umbral_semantico: float) -> Recuperador:
    """Crea el recuperador de un documento según la configuración.

    - Con reranker: candidatos sin filtrar + reranker + umbral de relevancia.
    - Sin reranker: búsqueda híbrida con sus filtros y los K_FINAL primeros.

    Args:
        base: Base vectorial (Chroma) del documento.
        bm25: Índice BM25 del mismo documento.
        umbral_semantico: Similitud mínima del modo de vectorización (solo sin reranker).

    Returns:
        Recuperador: Estrategia lista para la herramienta del agente.
    """
    if reranker_activo():
        reranker = crear_reranker(PROVEEDOR_RERANKER, MODELO_RERANKER, K_FINAL)
        return RecuperadorConReranking(crear_busqueda_hibrida(base, bm25, None), reranker, UMBRAL_RELEVANCIA)
    return RecuperadorHibrido(crear_busqueda_hibrida(base, bm25, umbral_semantico), K_FINAL)
