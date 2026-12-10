"""Embeddings abiertos que se ejecutan en el propio equipo con FastEmbed (ONNX)."""

import os

from fastembed import TextEmbedding
from fastembed.common.model_description import ModelSource, PoolingType
from langchain_core.embeddings import Embeddings

# Modelos E5: requieren prefijos distintos para preguntas y para fragmentos.
PREFIJO_CONSULTA = "query: "
PREFIJO_PASAJE = "passage: "
DIMENSIONES_E5_SMALL = 384


def registrar_modelo(nombre_modelo):
    """Registra en FastEmbed un modelo que no viene incluido de fábrica.

    multilingual-e5-small no está en el catálogo de FastEmbed, pero su
    repositorio de Hugging Face incluye la versión ONNX (onnx/model.onnx).

    Args:
        nombre_modelo: Repositorio de Hugging Face del modelo.
    """
    for modelo in TextEmbedding.list_supported_models():
        if modelo["model"] == nombre_modelo:
            return
    TextEmbedding.add_custom_model(
        model=nombre_modelo,
        pooling=PoolingType.MEAN,
        normalization=True,
        sources=ModelSource(hf=nombre_modelo),
        dim=DIMENSIONES_E5_SMALL,
        model_file="onnx/model.onnx",
    )


class EmbeddingsLocales(Embeddings):
    """Embeddings de LangChain sobre un modelo E5 ejecutado con FastEmbed."""

    def __init__(self, nombre_modelo, carpeta_cache):
        """Descarga (la primera vez) y carga el modelo.

        Args:
            nombre_modelo: Repositorio de Hugging Face, por ejemplo
                "intfloat/multilingual-e5-small".
            carpeta_cache: Carpeta donde se guarda el modelo descargado.
        """
        # En Windows sin enlaces simbólicos, Hugging Face avisa en cada descarga.
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        registrar_modelo(nombre_modelo)
        self.modelo = TextEmbedding(nombre_modelo, cache_dir=str(carpeta_cache))

    def vectorizar(self, textos, prefijo):
        """Vectoriza textos con el prefijo que exige el modelo.

        Args:
            textos: Lista de textos.
            prefijo: PREFIJO_CONSULTA o PREFIJO_PASAJE.

        Returns:
            list[list[float]]: Un vector normalizado por texto.
        """
        con_prefijo = []
        for texto in textos:
            con_prefijo.append(prefijo + texto)
        vectores = []
        for vector in self.modelo.embed(con_prefijo):
            vectores.append(vector.tolist())
        return vectores

    def embed_documents(self, texts):
        """Vectoriza fragmentos de documentos (interfaz de LangChain).

        Args:
            texts: Textos de los fragmentos.

        Returns:
            list[list[float]]: Un vector por fragmento.
        """
        return self.vectorizar(texts, PREFIJO_PASAJE)

    def embed_query(self, text):
        """Vectoriza una pregunta (interfaz de LangChain).

        Args:
            text: Pregunta o consulta.

        Returns:
            list[float]: Vector de la consulta.
        """
        return self.vectorizar([text], PREFIJO_CONSULTA)[0]
