"""Pruebas del filtro por umbral de relevancia."""

from nucleo.preguntas.recuperacion.filtro_relevancia import filtrar_por_umbral
from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado

UMBRAL = 0.5


def crear_fragmento(pagina: int, nota: float | None) -> FragmentoRecuperado:
    """Crea un fragmento de prueba con una nota.

    Args:
        pagina: Página del fragmento.
        nota: Nota del reranker, o None.

    Returns:
        FragmentoRecuperado: Fragmento de prueba.
    """
    return FragmentoRecuperado(texto="texto", fuente="apuntes.pdf", pagina=pagina, nota=nota)


def test_conserva_los_que_alcanzan_el_umbral_en_orden() -> None:
    """Pasan las notas iguales o mayores al umbral, sin cambiar el orden."""
    fragmentos = [crear_fragmento(8, 0.9), crear_fragmento(4, 0.3), crear_fragmento(2, 0.5)]
    aprobados = filtrar_por_umbral(fragmentos, UMBRAL)
    paginas = []
    for fragmento in aprobados:
        paginas.append(fragmento.pagina)
    assert paginas == [8, 2]


def test_ninguno_supera_el_umbral() -> None:
    """Si todas las notas son bajas, la lista queda vacía."""
    fragmentos = [crear_fragmento(1, 0.1), crear_fragmento(3, 0.49)]
    assert filtrar_por_umbral(fragmentos, UMBRAL) == []


def test_fragmento_sin_nota_no_se_aprueba() -> None:
    """Sin nota del reranker no hay forma de saber si es relevante."""
    assert filtrar_por_umbral([crear_fragmento(1, None)], UMBRAL) == []


def test_lista_vacia() -> None:
    """Sin fragmentos, el resultado es una lista vacía."""
    assert filtrar_por_umbral([], UMBRAL) == []
