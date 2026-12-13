"""Sección Cuenta: datos del usuario, cambio de contraseña y cierre de sesión."""

import streamlit as st

from interfaz.estado import cerrar_sesion
from interfaz.recursos import obtener_repositorio_usuarios
from nucleo.usuarios.cuenta import cambiar_contrasena
from nucleo.usuarios.entidades import ErrorCuenta


def dibujar_cambio_contrasena(usuario):
    """Dibuja el formulario para cambiar la contraseña.

    Args:
        usuario: Usuario que inició sesión.
    """
    with st.form("formulario_cambio_contrasena", clear_on_submit=True, border=False):
        actual = st.text_input("Contraseña actual", type="password", key="cuenta_actual")
        nueva = st.text_input("Contraseña nueva", type="password", key="cuenta_nueva")
        confirmacion = st.text_input("Repite la contraseña nueva", type="password", key="cuenta_confirmacion")
        enviado = st.form_submit_button("Cambiar contraseña", icon=":material/lock_reset:", width="stretch")
    if not enviado:
        return
    try:
        cambiar_contrasena(obtener_repositorio_usuarios(), usuario["id"], actual, nueva, confirmacion)
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    st.success("Contraseña actualizada.", icon=":material/check_circle:")


def dibujar_cuenta(usuario):
    """Dibuja el desplegable de la cuenta del usuario.

    Args:
        usuario: Usuario que inició sesión.
    """
    with st.popover(usuario["nombre_usuario"], icon=":material/account_circle:", width="stretch", key="popover_cuenta"):
        st.markdown(f":small[:material/mail: {usuario['correo']}]")
        st.markdown("**Cambiar contraseña**")
        dibujar_cambio_contrasena(usuario)
        st.divider()
        st.button(
            "Cerrar sesión",
            icon=":material/logout:",
            on_click=cerrar_sesion,
            width="stretch",
            key="boton_cerrar_sesion",
        )
