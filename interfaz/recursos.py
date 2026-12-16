"""Recursos compartidos que se crean una sola vez por proceso (st.cache_resource)."""

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver

from configuracion.modelos import obtener_umbral
from configuracion.rutas import ARCHIVO_BASE_DATOS, obtener_carpeta_base_vectorial
from nucleo.documentos.almacen import abrir_base, crear_cliente
from nucleo.ia.modelos import crear_embeddings, crear_modelo
from nucleo.preguntas.recuperacion.fabrica import crear_recuperador
from nucleo.preguntas.recuperacion.hibrido import crear_bm25, leer_fragmentos
from nucleo.usuarios.repositorio_sqlite import RepositorioSqlite


@st.cache_resource(show_spinner="Cargando el modelo de vectorización (la primera vez puede tardar)…")
def obtener_embeddings(proveedor):
    """Crea una sola vez los embeddings de cada modo de vectorización.

    Args:
        proveedor: "local" o "voyage".

    Returns:
        Embeddings: Embeddings compartidos.
    """
    return crear_embeddings(proveedor)


@st.cache_resource(show_spinner=False, max_entries=64)
def obtener_cliente_chroma(id_usuario, proveedor):
    """Crea una sola vez el cliente de Chroma de cada usuario y modo.

    Args:
        id_usuario: Dueño de la biblioteca.
        proveedor: "local" o "voyage".

    Returns:
        chromadb.ClientAPI: Cliente sobre la base vectorial del usuario.
    """
    return crear_cliente(obtener_carpeta_base_vectorial(id_usuario, proveedor))


@st.cache_resource(show_spinner="Preparando la búsqueda por palabras…", max_entries=64)
def obtener_bm25(id_usuario, proveedor, nombre_coleccion):
    """Crea una sola vez el índice BM25 de cada documento, con los fragmentos de su colección.

    Args:
        id_usuario: Dueño de la biblioteca.
        proveedor: "local" o "voyage" (cada modo tiene su propia base).
        nombre_coleccion: Colección del documento.

    Returns:
        BM25Retriever: Índice por palabras del documento.
    """
    return crear_bm25(leer_fragmentos(obtener_cliente_chroma(id_usuario, proveedor), nombre_coleccion))


@st.cache_resource(show_spinner=False, max_entries=64)
def obtener_recuperador(id_usuario, proveedor, nombre_coleccion):
    """Crea una sola vez el recuperador (búsqueda híbrida y, si está activo, reranker) de cada documento.

    Args:
        id_usuario: Dueño de la biblioteca.
        proveedor: "local" o "voyage".
        nombre_coleccion: Colección del documento.

    Returns:
        Recuperador: Estrategia de recuperación del documento.
    """
    base = abrir_base(obtener_cliente_chroma(id_usuario, proveedor), nombre_coleccion, obtener_embeddings(proveedor))
    return crear_recuperador(base, obtener_bm25(id_usuario, proveedor, nombre_coleccion), obtener_umbral(proveedor))


def invalidar_recuperadores(id_usuario, proveedor, nombre_coleccion):
    """Borra de la caché el índice BM25 y el recuperador de un documento que se indexó, reemplazó o eliminó.

    Args:
        id_usuario: Dueño de la biblioteca.
        proveedor: "local" o "voyage".
        nombre_coleccion: Colección del documento.
    """
    obtener_bm25.clear(id_usuario, proveedor, nombre_coleccion)
    obtener_recuperador.clear(id_usuario, proveedor, nombre_coleccion)


@st.cache_resource(show_spinner=False)
def obtener_checkpointer():
    """Crea una sola vez la memoria de las conversaciones.

    Returns:
        InMemorySaver: Checkpointer compartido; cada conversación usa su thread_id.
    """
    return InMemorySaver()


@st.cache_resource(show_spinner=False, max_entries=8)
def obtener_modelo(nombre_modelo):
    """Crea una sola vez cada modelo de Anthropic que se elija.

    Args:
        nombre_modelo: Identificador del modelo.

    Returns:
        ChatAnthropic: Modelo configurado.
    """
    return crear_modelo(nombre_modelo)


@st.cache_resource(show_spinner=False)
def obtener_repositorio_usuarios():
    """Crea una sola vez el repositorio de cuentas.

    Para cambiar de base de datos, se devuelve aquí otra implementación
    de RepositorioUsuarios (por ejemplo, una con PostgreSQL).

    Returns:
        RepositorioSqlite: Repositorio sobre datos/usuarios.db.
    """
    return RepositorioSqlite(ARCHIVO_BASE_DATOS)

