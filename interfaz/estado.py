"""Estado de la sesión de Streamlit: usuario, conversación y selecciones."""

import uuid

import streamlit as st

from configuracion.entorno import hay_clave_voyage
from configuracion.modelos import MODELO_POR_DEFECTO, elegir_proveedor_embeddings

# Claves de los widgets cuyo valor se lee o se modifica desde el código.
CLAVE_MODELO = "selector_modelo"
CLAVE_DOCUMENTO = "selector_documento"
CLAVE_DOCUMENTO_RESUMEN = "selector_documento_resumen"
CLAVE_VECTORIZACION = "selector_vectorizacion"


def proveedor_inicial():
    """Modo de vectorización con el que arranca la sesión.

    Returns:
        str: El modo configurado; "local" si es "voyage" y falta su clave.
    """
    proveedor = elegir_proveedor_embeddings()
    if proveedor == "voyage" and not hay_clave_voyage():
        return "local"
    return proveedor


def iniciar_estado():
    """Inicializa en un solo lugar todos los valores de st.session_state."""
    valores_iniciales = {
        # Cuenta
        "usuario": None,
        "verificacion_pendiente": None,
        "recuperacion_correo": None,
        "codigo_en_pantalla": None,
        # Conversación
        "historial": [],
        "id_conversacion": str(uuid.uuid4()),
        "firma_conversacion": None,
        "agente": None,
        "firma_agente": None,
        # Biblioteca
        "archivos_procesados": set(),
        "avisos_documentos": [],
        "notificaciones": [],
        "version_cargador": 0,
        "reemplazos_pendientes": [],
        # Resumen
        "resumen_generado": None,
        "version_cargador_resumen": 0,
        # Ficha técnica
        "fichas": [],
        "version_cargador_coleccion": 0,
        # Widgets
        CLAVE_MODELO: MODELO_POR_DEFECTO,
        CLAVE_DOCUMENTO: None,
        CLAVE_DOCUMENTO_RESUMEN: None,
        CLAVE_VECTORIZACION: proveedor_inicial(),
    }
    for clave, valor in valores_iniciales.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor


def usuario_actual():
    """Usuario que inició sesión.

    Returns:
        dict | None: Claves id, nombre_usuario y correo; None si nadie inició sesión.
    """
    return st.session_state["usuario"]


def cerrar_sesion():
    """Borra todo el estado de la sesión (callback del botón Cerrar sesión)."""
    st.session_state.clear()


def nueva_conversacion():
    """Empieza una conversación nueva: otro thread_id y el historial visible vacío."""
    st.session_state["id_conversacion"] = str(uuid.uuid4())
    st.session_state["historial"] = []


def sincronizar_conversacion(firma):
    """Crea una conversación nueva si cambió el modelo, la vectorización o el documento.

    Args:
        firma: Tupla que identifica la configuración actual de la conversación.

    Returns:
        bool: True si se empezó una conversación nueva por un cambio.
    """
    anterior = st.session_state["firma_conversacion"]
    st.session_state["firma_conversacion"] = firma
    if anterior is not None and anterior != firma:
        nueva_conversacion()
        return True
    return False


def agregar_mensaje(mensaje):
    """Agrega un mensaje al historial visible.

    Args:
        mensaje: Diccionario con al menos las claves rol y contenido.
    """
    st.session_state["historial"].append(mensaje)


def registrar_aviso(texto):
    """Guarda un aviso de la biblioteca para mostrarlo en la barra lateral.

    Args:
        texto: Mensaje del aviso.
    """
    if texto not in st.session_state["avisos_documentos"]:
        st.session_state["avisos_documentos"].append(texto)


def limpiar_avisos():
    """Borra los avisos de la biblioteca."""
    st.session_state["avisos_documentos"] = []


def notificar(texto):
    """Guarda un mensaje breve para mostrarlo como notificación en la siguiente ejecución.

    Args:
        texto: Mensaje de la notificación.
    """
    st.session_state["notificaciones"].append(texto)


def mostrar_notificaciones():
    """Muestra y vacía las notificaciones pendientes."""
    for texto in st.session_state["notificaciones"]:
        st.toast(texto, icon=":material/check_circle:")
    st.session_state["notificaciones"] = []
