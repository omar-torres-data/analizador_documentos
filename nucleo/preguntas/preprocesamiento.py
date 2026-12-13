"""Preprocesamiento de texto en español para la búsqueda por palabras (BM25)."""

import re
import unicodedata

# Palabras muy frecuentes que no indican el tema de una consulta.
PALABRAS_VACIAS = frozenset(
    {
        "a", "al", "algo", "como", "con", "cual", "cuales", "cuando", "de", "del", "donde",
        "el", "ella", "ellos", "en", "es", "esa", "ese", "eso", "esta", "este", "esto",
        "hay", "la", "las", "le", "les", "lo", "los", "me", "mi", "mis", "muy", "no", "o",
        "para", "pero", "por", "que", "quien", "se", "si", "sin", "sobre", "son", "su",
        "sus", "te", "tiene", "tu", "un", "una", "uno", "unos", "unas", "y", "ya", "yo",
        "the", "of", "and", "to", "in", "is", "what", "how",
    }
)


def quitar_tildes(texto):
    """Quita tildes y diacríticos: "búsqueda" -> "busqueda".

    Args:
        texto: Texto de partida.

    Returns:
        str: Texto sin diacríticos.
    """
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = []
    for caracter in descompuesto:
        if not unicodedata.combining(caracter):
            sin_tildes.append(caracter)
    return "".join(sin_tildes)


def preprocesar_texto(texto):
    """Convierte un texto en la lista de palabras que compara BM25.

    Pasa a minúsculas, quita las tildes y cambia los signos de puntuación
    por espacios antes de separar las palabras.

    Args:
        texto: Texto de un fragmento o de una consulta.

    Returns:
        list[str]: Palabras normalizadas.
    """
    normalizado = quitar_tildes(texto.lower())
    normalizado = re.sub(r"[^\w\s]|_", " ", normalizado)
    return normalizado.split()


def obtener_palabras_clave(texto):
    """Palabras normalizadas de un texto que no son palabras vacías.

    Args:
        texto: Texto de partida.

    Returns:
        set[str]: Palabras significativas.
    """
    palabras = set()
    for palabra in preprocesar_texto(texto):
        if palabra not in PALABRAS_VACIAS:
            palabras.add(palabra)
    return palabras
