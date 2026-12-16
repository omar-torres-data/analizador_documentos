"""Pruebas del flujo de recuperación con y sin reranker, usando dobles de prueba."""

from typing import cast

import pytest
from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

import nucleo.preguntas.recuperacion.fabrica as fabrica
from nucleo.preguntas.recuperacion.con_reranking import RecuperadorConReranking
from nucleo.preguntas.recuperacion.hibrido import RecuperadorHibrido
from tests.conftest import RerankerFalso, RetrieverFijo

UMBRAL = 0.5
K_FINAL = 3
UMBRAL_SEMANTICO = 0.8
# Objetos de relleno: la fábrica los pasa a crear_busqueda_hibrida, que en estas pruebas es un doble.
BASE_FALSA = cast(Chroma, object())
BM25_FALSO = cast(BM25Retriever, object())


def obtener_paginas(fragmentos: list) -> list[int]:
    """Páginas de una lista de fragmentos, en orden.

    Args:
        fragmentos: Fragmentos recuperados.

    Returns:
        list[int]: Sus páginas.
    """
    paginas = []
    for fragmento in fragmentos:
        paginas.append(fragmento.pagina)
    return paginas


def test_sin_reranker_toma_los_primeros_k(candidatos: list[Document]) -> None:
    """Sin reranker se entregan los K_FINAL primeros de la búsqueda híbrida, sin nota."""
    recuperador = RecuperadorHibrido(RetrieverFijo(documentos=candidatos), K_FINAL)
    fragmentos = recuperador.recuperar("cualquier pregunta")
    assert obtener_paginas(fragmentos) == [2, 4, 8]
    assert fragmentos[0].nota is None


def test_con_reranker_reordena_y_filtra(candidatos: list[Document]) -> None:
    """El reranker pone primero la página 8 y el umbral deja fuera la nota baja."""
    reranker = RerankerFalso(notas_por_pagina={8: 0.92, 5: 0.71, 2: 0.2}, cantidad=K_FINAL)
    recuperador = RecuperadorConReranking(RetrieverFijo(documentos=candidatos), reranker, UMBRAL)
    fragmentos = recuperador.recuperar("¿Cómo recorro un grafo nivel por nivel?")
    assert obtener_paginas(fragmentos) == [8, 5]
    assert fragmentos[0].nota == pytest.approx(0.92)


def test_con_reranker_ningun_fragmento_aprobado(candidatos: list[Document]) -> None:
    """Si ninguna nota alcanza el umbral, no se entrega ningún fragmento."""
    reranker = RerankerFalso(notas_por_pagina={8: 0.1, 4: 0.05}, cantidad=K_FINAL)
    recuperador = RecuperadorConReranking(RetrieverFijo(documentos=candidatos), reranker, UMBRAL)
    assert recuperador.recuperar("¿Quién ganó el mundial de fútbol?") == []


def test_sin_candidatos(candidatos: list[Document]) -> None:
    """Si la etapa 1 no encuentra nada, ninguna estrategia inventa fragmentos."""
    vacio = RetrieverFijo(documentos=[])
    reranker = RerankerFalso(notas_por_pagina={}, cantidad=K_FINAL)
    assert RecuperadorHibrido(vacio, K_FINAL).recuperar("pregunta") == []
    assert RecuperadorConReranking(vacio, reranker, UMBRAL).recuperar("pregunta") == []


def preparar_fabrica(monkeypatch: pytest.MonkeyPatch, usar: bool, disponible: bool, candidatos: list[Document]) -> None:
    """Reemplaza en la fábrica la configuración y las piezas externas por dobles.

    Args:
        monkeypatch: Herramienta de pytest para reemplazar atributos.
        usar: Valor de USAR_RERANKER.
        disponible: Si el proveedor del reranker está disponible (tiene clave).
        candidatos: Documentos que devuelve la búsqueda híbrida falsa.
    """
    monkeypatch.setattr(fabrica, "USAR_RERANKER", usar)
    monkeypatch.setattr(fabrica, "reranker_disponible", lambda proveedor: disponible)
    monkeypatch.setattr(fabrica, "crear_busqueda_hibrida", lambda base, bm25, umbral: RetrieverFijo(documentos=candidatos))
    monkeypatch.setattr(
        fabrica, "crear_reranker", lambda proveedor, modelo, cantidad: RerankerFalso(notas_por_pagina={}, cantidad=cantidad)
    )


def test_fabrica_usa_reranker_si_esta_activo_y_disponible(monkeypatch: pytest.MonkeyPatch, candidatos: list[Document]) -> None:
    """Con USAR_RERANKER y clave, la fábrica entrega el recuperador de dos etapas."""
    preparar_fabrica(monkeypatch, True, True, candidatos)
    assert isinstance(fabrica.crear_recuperador(BASE_FALSA, BM25_FALSO, UMBRAL_SEMANTICO), RecuperadorConReranking)


def test_fabrica_sin_clave_usa_busqueda_hibrida(monkeypatch: pytest.MonkeyPatch, candidatos: list[Document]) -> None:
    """Sin clave del proveedor, la fábrica vuelve a la búsqueda híbrida sola."""
    preparar_fabrica(monkeypatch, True, False, candidatos)
    assert isinstance(fabrica.crear_recuperador(BASE_FALSA, BM25_FALSO, UMBRAL_SEMANTICO), RecuperadorHibrido)


def test_fabrica_con_reranker_desactivado(monkeypatch: pytest.MonkeyPatch, candidatos: list[Document]) -> None:
    """Con USAR_RERANKER en False no se usa el reranker aunque haya clave."""
    preparar_fabrica(monkeypatch, False, True, candidatos)
    assert isinstance(fabrica.crear_recuperador(BASE_FALSA, BM25_FALSO, UMBRAL_SEMANTICO), RecuperadorHibrido)
