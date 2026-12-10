"""Formulario de inicio de sesión."""

from dataclasses import asdict

import streamlit as st

from interfaz.recursos import obtener_repositorio_usuarios
from nucleo.usuarios.entidades import CuentaSinVerificar, ErrorCuenta
from nucleo.usuarios.sesion import iniciar_sesion


def entrar(usuario):
    """Guarda el usuario en la sesión y recarga la página.

    Args:
        usuario: Usuario que inició sesión.
    """
    st.session_state["usuario"] = asdict(usuario)
    st.session_state["codigo_en_pantalla"] = None
    st.rerun()


def dibujar_inicio_sesion():
    """Dibuja el formulario y atiende el inicio de sesión."""
    with st.form("formulario_inicio_sesion", border=False):
        identificador = st.text_input("Usuario o correo", autocomplete="username", key="entrar_usuario")
        contrasena = st.text_input(
            "Contraseña", type="password", autocomplete="current-password", key="entrar_contrasena"
        )
        enviado = st.form_submit_button("Iniciar sesión", type="primary", width="stretch")
    if not enviado:
        return
    try:
        usuario = iniciar_sesion(obtener_repositorio_usuarios(), identificador, contrasena)
    except CuentaSinVerificar as error:
        st.session_state["verificacion_pendiente"] = error.id_usuario
        st.rerun()
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    entrar(usuario)
