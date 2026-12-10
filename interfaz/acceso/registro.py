"""Formulario para crear una cuenta."""

import streamlit as st

from configuracion.seguridad import EXIGIR_VERIFICACION_CORREO, LONGITUD_MINIMA_CONTRASENA
from interfaz.acceso.enviador import guardar_codigo_de_prueba, obtener_enviador
from interfaz.recursos import obtener_repositorio_usuarios
from nucleo.usuarios.entidades import ErrorCuenta
from nucleo.usuarios.registro import registrar_usuario


def dibujar_registro():
    """Dibuja el formulario y crea la cuenta."""
    with st.form("formulario_registro", border=False):
        nombre_usuario = st.text_input("Nombre de usuario", autocomplete="username", key="registro_usuario")
        correo = st.text_input("Correo electrónico", autocomplete="email", key="registro_correo")
        contrasena = st.text_input(
            "Contraseña",
            type="password",
            autocomplete="new-password",
            key="registro_contrasena",
            help=f"Al menos {LONGITUD_MINIMA_CONTRASENA} caracteres, con letras y números.",
        )
        confirmacion = st.text_input(
            "Repite la contraseña", type="password", autocomplete="new-password", key="registro_confirmacion"
        )
        enviado = st.form_submit_button("Crear cuenta", type="primary", width="stretch")
    if not enviado:
        return
    try:
        enviador = obtener_enviador()
        cuenta = registrar_usuario(
            obtener_repositorio_usuarios(), enviador, nombre_usuario, correo, contrasena, confirmacion
        )
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    guardar_codigo_de_prueba(enviador)
    if EXIGIR_VERIFICACION_CORREO:
        st.session_state["verificacion_pendiente"] = cuenta.id
        st.rerun()
    st.success("Cuenta creada. Ya puedes iniciar sesión.", icon=":material/check_circle:")
