"""Creación del modelo de lenguaje y de los embeddings."""

from langchain_anthropic import ChatAnthropic
from langchain_voyageai import VoyageAIEmbeddings

from nucleo.ia.embeddings_locales import EmbeddingsLocales
from configuracion.modelos import ESFUERZO, MAX_TOKENS, obtener_modelo_embeddings
from configuracion.rutas import CARPETA_MODELOS


def crear_modelo(nombre_modelo, max_tokens=MAX_TOKENS):
    """Crea el modelo de chat de Anthropic.

    La clave se lee de la variable de entorno ANTHROPIC_API_KEY.

    Args:
        nombre_modelo: Identificador del modelo, por ejemplo "claude-haiku-5-5".
        max_tokens: Longitud máxima de la respuesta (por defecto, la del chat).

    Returns:
        ChatAnthropic: Modelo configurado con esfuerzo bajo.
    """
    return ChatAnthropic(
        model=nombre_modelo,
        max_tokens=max_tokens,
        output_config={"effort": ESFUERZO},
    )


def crear_embeddings(proveedor):
    """Crea los embeddings del modo de vectorización elegido.

    - "local": modelo abierto ejecutado en el equipo con FastEmbed (sin clave).
    - "voyage": API de Voyage AI (clave en VOYAGE_API_KEY).

    Args:
        proveedor: "local" o "voyage".

    Returns:
        Embeddings: Objeto con embed_documents y embed_query, igual para ambos.
    """
    nombre_modelo = obtener_modelo_embeddings(proveedor)
    if proveedor == "voyage":
        return VoyageAIEmbeddings(model=nombre_modelo)
    return EmbeddingsLocales(nombre_modelo, CARPETA_MODELOS)
