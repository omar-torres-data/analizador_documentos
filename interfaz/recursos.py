"""Recursos compartidos que se crean una sola vez por proceso (st.cache_resource)."""

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver

from configuracion.rutas import ARCHIVO_BASE_DATOS, obtener_carpeta_base_vectorial
from nucleo.documentos.almacen import crear_cliente
from nucleo.ia.modelos import crear_embeddings, crear_modelo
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

