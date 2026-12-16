"""Configuración de pytest: permite importar los paquetes del proyecto y define dobles de prueba."""

import sys
from collections.abc import Sequence
from pathlib import Path

import pytest
from langchain_core.callbacks import CallbackManagerForRetrieverRun, Callbacks
from langchain_core.documents import BaseDocumentCompressor, Document
from langchain_core.retrievers import BaseRetriever

CARPETA_PROYECTO = Path(__file__).resolve().parent.parent
if str(CARPETA_PROYECTO) not in sys.path:
    sys.path.insert(0, str(CARPETA_PROYECTO))

from nucleo.preguntas.recuperacion.fragmento import CLAVE_NOTA_RERANKER  # noqa: E402


def crear_documento(texto: str, pagina: int, fuente: str = "apuntes.pdf") -> Document:
    """Crea un fragmento de prueba con la metadata que usa la aplicación.

    Args:
        texto: Contenido del fragmento.
        pagina: Página del fragmento.
        fuente: Nombre del archivo.

    Returns:
        Document: Fragmento de prueba.
    """
    return Document(page_content=texto, metadata={"fuente": fuente, "pagina": pagina})


class RetrieverFijo(BaseRetriever):
    """Doble de prueba: devuelve siempre los mismos documentos, sin buscar."""

    documentos: list[Document]

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> list[Document]:
        """Devuelve los documentos fijos.

        Args:
            query: Consulta (se ignora).
            run_manager: Gestor de callbacks de LangChain.

        Returns:
            list[Document]: Los documentos fijos, en su orden.
        """
        return list(self.documentos)


class RerankerFalso(BaseDocumentCompressor):
    """Doble de prueba de un reranker: asigna notas fijas por página y ordena de mayor a menor."""

    notas_por_pagina: dict[int, float]
    cantidad: int

    def compress_documents(
        self, documents: Sequence[Document], query: str, callbacks: Callbacks | None = None
    ) -> Sequence[Document]:
        """Anota cada documento con su nota y devuelve los mejores.

        Args:
            documents: Candidatos de la etapa 1.
            query: Consulta (se ignora).
            callbacks: Callbacks de LangChain (no se usan).

        Returns:
            Sequence[Document]: Los `cantidad` mejores, con relevance_score en la metadata.
        """
        anotados = []
        for documento in documents:
            metadata = dict(documento.metadata)
            metadata[CLAVE_NOTA_RERANKER] = self.notas_por_pagina.get(metadata["pagina"], 0.0)
            anotados.append(Document(page_content=documento.page_content, metadata=metadata))
        anotados.sort(key=obtener_nota, reverse=True)
        return anotados[: self.cantidad]


def obtener_nota(documento: Document) -> float:
    """Nota del reranker de un documento anotado, para ordenar.

    Args:
        documento: Documento con relevance_score.

    Returns:
        float: Nota del documento.
    """
    return documento.metadata[CLAVE_NOTA_RERANKER]


@pytest.fixture
def candidatos() -> list[Document]:
    """Candidatos de la etapa 1 en el orden de la búsqueda híbrida.

    Returns:
        list[Document]: Fragmentos de las páginas 2, 4, 8, 5 y 9.
    """
    paginas_y_textos = [
        (2, "Búsqueda binaria en un arreglo ordenado."),
        (4, "Merge sort divide el arreglo en mitades y las mezcla."),
        (8, "BFS recorre el grafo nivel por nivel con una cola."),
        (5, "Quicksort en el peor caso es O(n²)."),
        (9, "Tabla de complejidades: quicksort O(n²) en el peor caso."),
    ]
    documentos = []
    for pagina, texto in paginas_y_textos:
        documentos.append(crear_documento(texto, pagina))
    return documentos
