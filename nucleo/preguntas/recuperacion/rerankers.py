"""Registro de rerankers: para agregar otro proveedor basta con una función y una línea."""

from collections.abc import Callable

from langchain_core.documents import BaseDocumentCompressor
from langchain_voyageai import VoyageAIRerank

from configuracion.entorno import hay_clave_voyage


def crear_reranker_voyage(modelo: str, cantidad: int) -> BaseDocumentCompressor:
    """Crea el reranker de Voyage AI (lee la clave de VOYAGE_API_KEY).

    Args:
        modelo: Modelo de reranking, por ejemplo "rerank-3-lite".
        cantidad: Fragmentos que conserva (top_k).

    Returns:
        BaseDocumentCompressor: Reranker listo para ContextualCompressionRetriever.
    """
    return VoyageAIRerank(model=modelo, top_k=cantidad)


# Clave: nombre del proveedor. Valor: (función que crea el reranker, función que indica si está disponible).
PROVEEDORES_RERANKER: dict[str, tuple[Callable[[str, int], BaseDocumentCompressor], Callable[[], bool]]] = {
    "voyage": (crear_reranker_voyage, hay_clave_voyage),
}


def reranker_disponible(proveedor: str) -> bool:
    """Indica si el proveedor existe y tiene lo que necesita (por ejemplo, su clave).

    Args:
        proveedor: Clave de PROVEEDORES_RERANKER.

    Returns:
        bool: True si se puede usar.
    """
    if proveedor not in PROVEEDORES_RERANKER:
        return False
    _crear, esta_disponible = PROVEEDORES_RERANKER[proveedor]
    return esta_disponible()


def crear_reranker(proveedor: str, modelo: str, cantidad: int) -> BaseDocumentCompressor:
    """Crea el reranker del proveedor elegido.

    Args:
        proveedor: Clave de PROVEEDORES_RERANKER.
        modelo: Modelo de reranking.
        cantidad: Fragmentos que conserva.

    Returns:
        BaseDocumentCompressor: Reranker.

    Raises:
        KeyError: Si el proveedor no está registrado.
    """
    crear, _esta_disponible = PROVEEDORES_RERANKER[proveedor]
    return crear(modelo, cantidad)
