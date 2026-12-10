"""Formularios para restablecer la contraseña olvidada."""

import streamlit as st

from interfaz.acceso.enviador import guardar_codigo_de_prueba, mostrar_codigo_de_prueba, obtener_enviador
from interfaz.recursos import obtener_repositorio_usuarios
from nucleo.usuarios.entidades import ErrorCuenta
from nucleo.usuarios.recuperacion import restablecer_contrasena, solicitar_recuperacion


def reiniciar_recuperacion():
    """Vuelve al primer paso de la recuperación (callback)."""
    st.session_state["recuperacion_correo"] = None
    st.session_state["codigo_en_pantalla"] = None


def dibujar_solicitud():
    """Paso 1: pedir el correo y enviar el código."""
    with st.form("formulario_solicitud_recuperacion", border=False):
        correo = st.text_input("Correo de tu cuenta", autocomplete="email", key="recuperar_correo")
        enviado = st.form_submit_button("Enviar código", type="primary", width="stretch")
    if not enviado:
        return
    try:
        enviador = obtener_enviador()
        solicitar_recuperacion(obtener_repositorio_usuarios(), enviador, correo)
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    guardar_codigo_de_prueba(enviador)
    st.session_state["recuperacion_correo"] = correo
    st.rerun()


def dibujar_restablecimiento(correo):
    """Paso 2: pedir el código y la contraseña nueva.

    Args:
        correo: Correo al que se envió el código.
    """
    st.caption(f"Si {correo} tiene una cuenta, le enviamos un código.")
    mostrar_codigo_de_prueba()
    with st.form("formulario_restablecer", border=False):
        codigo = st.text_input("Código", max_chars=6, key="recuperar_codigo")
        contrasena = st.text_input(
            "Contraseña nueva", type="password", autocomplete="new-password", key="recuperar_contrasena"
        )
        confirmacion = st.text_input(
            "Repite la contraseña nueva", type="password", autocomplete="new-password", key="recuperar_confirmacion"
        )
        enviado = st.form_submit_button("Cambiar contraseña", type="primary", width="stretch")
    st.button("Usar otro correo", icon=":material/arrow_back:", type="tertiary", on_click=reiniciar_recuperacion)
    if not enviado:
        return
    try:
        restablecer_contrasena(obtener_repositorio_usuarios(), correo, codigo, contrasena, confirmacion)
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    reiniciar_recuperacion()
    st.success("Contraseña actualizada. Ya puedes iniciar sesión.", icon=":material/check_circle:")


def dibujar_recuperacion():
    """Dibuja el paso de la recuperación que corresponda."""
    correo = st.session_state["recuperacion_correo"]
    if correo:
        dibujar_restablecimiento(correo)
    else:
        dibujar_solicitud()
