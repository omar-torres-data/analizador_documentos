"""Filtro por umbral: solo pasan los fragmentos que el reranker considera relevantes."""

from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado


def filtrar_por_umbral(fragmentos: list[FragmentoRecuperado], umbral: float) -> list[FragmentoRecuperado]:
    """Conserva los fragmentos cuya nota alcanza el umbral, en el mismo orden.

    Un fragmento sin nota no se aprueba: el filtro solo tiene sentido con reranker.

    Args:
        fragmentos: Fragmentos con la nota del reranker.
        umbral: Nota mínima (de 0 a 1).

    Returns:
        list[FragmentoRecuperado]: Fragmentos aprobados; vacía si ninguno alcanza el umbral.
    """
    aprobados = []
    for fragmento in fragmentos:
        if fragmento.nota is not None and fragmento.nota >= umbral:
            aprobados.append(fragmento)
    return aprobados
