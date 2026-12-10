"""Fechas en UTC guardadas como texto ISO 8601."""

from datetime import UTC, datetime, timedelta


def ahora():
    """Fecha y hora actual en UTC.

    Returns:
        datetime: Momento actual con zona horaria.
    """
    return datetime.now(UTC)


def a_texto(momento):
    """Convierte una fecha a texto para guardarla.

    Args:
        momento: datetime con zona horaria.

    Returns:
        str: Fecha en formato ISO 8601.
    """
    return momento.isoformat()


def desde_texto(texto):
    """Convierte el texto guardado de nuevo en fecha.

    Args:
        texto: Fecha en formato ISO 8601.

    Returns:
        datetime: Fecha con zona horaria.
    """
    return datetime.fromisoformat(texto)


def dentro_de(minutos):
    """Fecha en texto dentro de cierta cantidad de minutos.

    Args:
        minutos: Minutos a sumar al momento actual.

    Returns:
        str: Fecha futura en formato ISO 8601.
    """
    return a_texto(ahora() + timedelta(minutes=minutos))


def ya_paso(texto):
    """Indica si una fecha guardada ya pasó.

    Args:
        texto: Fecha en formato ISO 8601.

    Returns:
        bool: True si la fecha es anterior al momento actual.
    """
    return desde_texto(texto) <= ahora()


def minutos_restantes(texto):
    """Minutos que faltan para una fecha guardada (al menos 1).

    Args:
        texto: Fecha en formato ISO 8601.

    Returns:
        int: Minutos restantes, redondeados hacia arriba.
    """
    segundos = (desde_texto(texto) - ahora()).total_seconds()
    return max(1, int(segundos // 60) + 1)
