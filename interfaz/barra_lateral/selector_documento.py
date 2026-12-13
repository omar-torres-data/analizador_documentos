"""Selector del documento que se va a procesar (uno a la vez)."""

import streamlit as st

from configuracion.especialidades import obtener_especialidad
from interfaz.estado import CLAVE_DOCUMENTO


def indexar_por_coleccion(documentos):
    """Organiza los documentos por nombre de colección.

    Args:
        documentos: Perfiles de los documentos.

    Returns:
        dict: {coleccion: perfil}.
    """
    por_coleccion = {}
    for documento in documentos:
        por_coleccion[documento["coleccion"]] = documento
    return por_coleccion


def descartar_eleccion_invalida(por_coleccion):
    """Quita la elección si el documento ya no está en la biblioteca.

    Args:
        por_coleccion: Documentos disponibles por colección.
    """
    if st.session_state[CLAVE_DOCUMENTO] not in por_coleccion:
        st.session_state[CLAVE_DOCUMENTO] = None


def mostrar_detalle(documento):
    """Muestra el resumen, las páginas y la especialidad de un documento.

    Args:
        documento: Perfil del documento.
    """
    especialidad = obtener_especialidad(documento["especialidad"])
    # Dentro del desplegable, st.caption toma un gris que no se lee sobre el fondo oscuro.
    st.markdown(
        f":small[{documento['resumen']}]  \n"
        f":small[{documento['paginas']} páginas · especialidad: {especialidad['nombre']}]"
    )


def dibujar_selector_documento(documentos):
    """Dibuja el desplegable para elegir un documento.

    Cada documento es una píldora: la elegida se pinta del color principal y,
    al elegir otra, la anterior vuelve a su color normal.

    Args:
        documentos: Perfiles de todos los documentos de la biblioteca.

    Returns:
        dict | None: Perfil del documento elegido.
    """
    por_coleccion = indexar_por_coleccion(documentos)
    descartar_eleccion_invalida(por_coleccion)
    if not documentos:
        st.caption(":material/info: Aún no hay documentos. Agrégalos con el desplegable de arriba.")
        return None

    def formatear_documento(nombre_coleccion):
        """Muestra el nombre del archivo en lugar del nombre de la colección."""
        return por_coleccion[nombre_coleccion]["fuente"]

    elegida = st.session_state[CLAVE_DOCUMENTO]
    etiqueta = formatear_documento(elegida) if elegida else "Elegir documento"
    with st.popover(etiqueta, icon=":material/folder_open:", width="stretch", key="popover_documento"):
        st.markdown(f":small[Tu biblioteca · {len(documentos)} documentos. Pulsa el que quieres consultar.]")
        elegida = st.pills(
            "Documento",
            list(por_coleccion),
            selection_mode="single",
            format_func=formatear_documento,
            key=CLAVE_DOCUMENTO,
            label_visibility="collapsed",
        )
        if elegida:
            st.divider()
            mostrar_detalle(por_coleccion[elegida])

    if not elegida:
        st.caption(":material/radio_button_unchecked: Ningún documento elegido.")
        return None
    st.badge("Documento activo", icon=":material/check_circle:", color="green")
    return por_coleccion[elegida]
