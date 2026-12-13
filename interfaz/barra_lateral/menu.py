"""Arma el menú lateral completo y devuelve la configuración elegida."""

import streamlit as st

from configuracion.especialidades import construir_asistente
from interfaz.barra_lateral.ajustes import (
    dibujar_ajustes,
    modelo_actual,
    proveedor_actual,
    revisar_clave_voyage,
)
from interfaz.barra_lateral.biblioteca import (
    dibujar_carga,
    dibujar_eliminacion,
    dibujar_reemplazos_pendientes,
    listar_biblioteca,
    mostrar_avisos,
)
from interfaz.barra_lateral.cuenta import dibujar_cuenta
from interfaz.barra_lateral.selector_documento import dibujar_selector_documento
from interfaz.componentes.logotipo import dibujar_logotipo
from interfaz.estado import mostrar_notificaciones, nueva_conversacion
from configuracion.rutas import obtener_carpeta_documentos_antigua, obtener_carpeta_preguntas
from interfaz.formato import formatear_proveedor, nombre_corto_modelo
from nucleo.documentos.mantenimiento import trasladar_carpeta_antigua


def etiqueta_seccion(texto):
    """Escribe el rótulo de una sección del menú en mayúsculas pequeñas.

    Args:
        texto: Nombre de la sección.
    """
    st.caption(f"**{texto.upper()}**")


def dibujar_boton_nueva_conversacion():
    """Dibuja la acción principal del menú."""
    st.button(
        "Nueva conversación",
        key="boton_nueva_conversacion",
        icon=":material/add_comment:",
        on_click=nueva_conversacion,
        width="stretch",
        type="primary",
    )


def dibujar_biblioteca(id_usuario):
    """Dibuja la biblioteca de preguntas: carga, reemplazo, eliminación y documento elegido.

    Args:
        id_usuario: Dueño de la biblioteca.

    Returns:
        dict | None: Perfil del documento elegido.
    """
    mostrar_notificaciones()
    # Las versiones anteriores guardaban la biblioteca en documentos/.
    trasladar_carpeta_antigua(obtener_carpeta_documentos_antigua(id_usuario), obtener_carpeta_preguntas(id_usuario))
    dibujar_carga(id_usuario)
    dibujar_reemplazos_pendientes(id_usuario)
    mostrar_avisos()
    documento = dibujar_selector_documento(listar_biblioteca(id_usuario))
    if documento:
        dibujar_eliminacion(id_usuario, documento)
    return documento


def dibujar_pie():
    """Muestra el modelo y el modo de vectorización en uso."""
    st.caption(
        f":material/memory: {nombre_corto_modelo(modelo_actual())}  \n"
        f":material/hub: Vectorización {formatear_proveedor(proveedor_actual()).lower()}"
    )


def armar_contexto(id_usuario, documento):
    """Reúne la configuración que usan las pestañas.

    Args:
        id_usuario: Usuario que inició sesión.
        documento: Perfil del documento elegido o None.

    Returns:
        dict: Claves id_usuario, modelo, proveedor, documento, documentos y asistente.
    """
    documentos = [documento] if documento else []
    return {
        "id_usuario": id_usuario,
        "modelo": modelo_actual(),
        "proveedor": proveedor_actual(),
        "documento": documento,
        "documentos": documentos,
        "asistente": construir_asistente(documentos),
    }


def dibujar_barra_lateral(usuario):
    """Dibuja el menú lateral: logotipo, acción principal, biblioteca, ajustes y cuenta.

    Args:
        usuario: Usuario que inició sesión.

    Returns:
        dict: Configuración elegida (ver armar_contexto).
    """
    falta_clave = revisar_clave_voyage()
    with st.sidebar:
        dibujar_logotipo()
        dibujar_boton_nueva_conversacion()

        st.divider()
        etiqueta_seccion("Biblioteca")
        documento = dibujar_biblioteca(usuario["id"])

        st.divider()
        etiqueta_seccion("Ajustes")
        dibujar_ajustes(falta_clave)

        st.divider()
        etiqueta_seccion("Cuenta")
        dibujar_cuenta(usuario)
        dibujar_pie()
    return armar_contexto(usuario["id"], documento)
