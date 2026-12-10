"""Pantalla para confirmar el correo con el código recibido."""

import streamlit as st

from interfaz.acceso.enviador import guardar_codigo_de_prueba, mostrar_codigo_de_prueba, obtener_enviador
from interfaz.acceso.inicio_sesion import entrar
from interfaz.recursos import obtener_repositorio_usuarios
from nucleo.usuarios.entidades import ErrorCuenta
from nucleo.usuarios.registro import reenviar_verificacion, verificar_correo


def cancelar_verificacion():
    """Vuelve a la pantalla de acceso (callback)."""
    st.session_state["verificacion_pendiente"] = None
    st.session_state["codigo_en_pantalla"] = None


def reenviar_codigo(id_usuario):
    """Envía un código nuevo y avisa del resultado.

    Args:
        id_usuario: Cuenta pendiente de confirmar.
    """
    try:
        enviador = obtener_enviador()
        reenviar_verificacion(obtener_repositorio_usuarios(), enviador, id_usuario)
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    guardar_codigo_de_prueba(enviador)
    st.toast("Te enviamos un código nuevo.", icon=":material/mail:")


def dibujar_verificacion(id_usuario):
    """Dibuja el formulario del código y, si es correcto, inicia la sesión.

    Args:
        id_usuario: Cuenta pendiente de confirmar.
    """
    st.subheader("Confirma tu correo", anchor=False)
    st.caption("Escribe el código que enviamos a tu correo.")
    with st.form("formulario_verificacion", border=False):
        codigo = st.text_input("Código", max_chars=6, key="verificacion_codigo")
        enviado = st.form_submit_button("Confirmar", type="primary", width="stretch")
    if st.button("Enviar un código nuevo", icon=":material/refresh:", type="tertiary"):
        reenviar_codigo(id_usuario)
    mostrar_codigo_de_prueba()
    st.button("Volver", icon=":material/arrow_back:", type="tertiary", on_click=cancelar_verificacion)
    if not enviado:
        return
    try:
        usuario = verificar_correo(obtener_repositorio_usuarios(), id_usuario, codigo)
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    st.session_state["verificacion_pendiente"] = None
    entrar(usuario)
