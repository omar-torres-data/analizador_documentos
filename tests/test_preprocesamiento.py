"""Pruebas del preprocesamiento en español para BM25."""

from nucleo.preguntas.preprocesamiento import obtener_palabras_clave, preprocesar_texto


def test_pasa_a_minusculas() -> None:
    """Las mayúsculas no cambian la búsqueda."""
    assert preprocesar_texto("BFS Grafo") == ["bfs", "grafo"]


def test_quita_tildes_y_dieresis() -> None:
    """Las tildes y la diéresis se eliminan, la eñe se conserva como n."""
    assert preprocesar_texto("Búsqueda pingüino año") == ["busqueda", "pinguino", "ano"]


def test_cambia_puntuacion_por_espacios() -> None:
    """Los signos de puntuación no quedan pegados a las palabras."""
    assert preprocesar_texto("¿Qué es O(n log n)? merge-sort, quicksort.") == [
        "que", "es", "o", "n", "log", "n", "merge", "sort", "quicksort",
    ]


def test_texto_vacio() -> None:
    """Un texto vacío no produce palabras."""
    assert preprocesar_texto("") == []


def test_palabras_clave_sin_palabras_vacias() -> None:
    """Las palabras vacías no cuentan como palabras significativas."""
    assert obtener_palabras_clave("¿Qué requisito tiene la búsqueda binaria?") == {
        "requisito", "busqueda", "binaria",
    }
