"""Sección Ajustes: modelo de Claude y modo de vectorización."""

import streamlit as st

from configuracion.entorno import VARIABLE_VOYAGE, hay_clave_voyage
from configuracion.modelos import MODELOS_DISPONIBLES, OPCIONES_EMBEDDINGS, obtener_modelo_embeddings
from interfaz.estado import CLAVE_MODELO, CLAVE_VECTORIZACION
from interfaz.formato import formatear_modelo, formatear_proveedor


def proveedor_actual():
    """Modo de vectorización elegido.

    Returns:
        str: "local" o "voyage".
    """
    return st.session_state[CLAVE_VECTORIZACION]


def modelo_actual():
    """Modelo de Claude elegido.

    Returns:
        str: Identificador del modelo.
    """
    return st.session_state[CLAVE_MODELO]


def revisar_clave_voyage():
    """Vuelve al modo local si se eligió Voyage AI sin su clave.

    Se llama antes de dibujar la biblioteca, que ya usa el modo elegido.

    Returns:
        bool: True si faltaba la clave y se cambió al modo local.
    """
    if proveedor_actual() == "voyage" and not hay_clave_voyage():
        st.session_state[CLAVE_VECTORIZACION] = "local"
        return True
    return False


def dibujar_ajustes(falta_clave):
    """Dibuja el desplegable con el modelo de Claude y el modo de vectorización.

    Args:
        falta_clave: True si se pidió Voyage AI sin clave y se volvió al modo local.
    """
    with st.expander("Modelo y vectorización", icon=":material/tune:"):
        st.selectbox(
            "Modelo de Claude",
            list(MODELOS_DISPONIBLES),
            format_func=formatear_modelo,
            key=CLAVE_MODELO,
            help="Cambiar de modelo inicia una conversación nueva.",
        )
        st.segmented_control(
            "Modo de vectorización",
            list(OPCIONES_EMBEDDINGS),
            format_func=formatear_proveedor,
            key=CLAVE_VECTORIZACION,
            required=True,
            width="stretch",
            help="Cada modo tiene su propia biblioteca: un PDF cargado en un modo "
            "hay que cargarlo también en el otro.",
        )
        if falta_clave:
            st.warning(
                f"Voyage AI necesita la variable {VARIABLE_VOYAGE[0]}. Se usa el modo local.",
                icon=":material/key_off:",
            )
        st.caption(f":material/hub: {obtener_modelo_embeddings(proveedor_actual())}")
