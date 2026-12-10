"""Formulario para crear una cuenta."""

import streamlit as st

from configuracion.seguridad import (
    EXIGIR_LETRA_Y_NUMERO,
    EXIGIR_VERIFICACION_CORREO,
    LONGITUD_MINIMA_CONTRASENA,
)
from interfaz.acceso.enviador import guardar_codigo_de_prueba, obtener_enviador
from interfaz.acceso.inicio_sesion import entrar
from interfaz.recursos import obtener_repositorio_usuarios
from nucleo.usuarios.entidades import ErrorCuenta
from nucleo.usuarios.registro import registrar_usuario


def describir_regla_contrasena():
    """Texto de ayuda con las reglas de la contraseña.

    Returns:
        str: Por ejemplo "Al menos 6 caracteres."
    """
    regla = f"Al menos {LONGITUD_MINIMA_CONTRASENA} caracteres"
    if EXIGIR_LETRA_Y_NUMERO:
        regla = regla + ", con letras y números"
    return regla + "."


def dibujar_registro():
    """Dibuja el formulario, crea la cuenta y entra (o pide confirmar el correo)."""
    with st.form("formulario_registro", border=False):
        nombre_usuario = st.text_input("Nombre de usuario", autocomplete="username", key="registro_usuario")
        correo = st.text_input("Correo electrónico", autocomplete="email", key="registro_correo")
        contrasena = st.text_input(
            "Contraseña",
            type="password",
            autocomplete="new-password",
            key="registro_contrasena",
            help=describir_regla_contrasena(),
        )
        confirmacion = st.text_input(
            "Repite la contraseña", type="password", autocomplete="new-password", key="registro_confirmacion"
        )
        enviado = st.form_submit_button("Crear cuenta", type="primary", width="stretch")
    if not enviado:
        return
    try:
        enviador = obtener_enviador() if EXIGIR_VERIFICACION_CORREO else None
        cuenta = registrar_usuario(
            obtener_repositorio_usuarios(), enviador, nombre_usuario, correo, contrasena, confirmacion
        )
    except ErrorCuenta as error:
        st.error(str(error), icon=":material/error:")
        return
    if EXIGIR_VERIFICACION_CORREO:
        guardar_codigo_de_prueba(enviador)
        st.session_state["verificacion_pendiente"] = cuenta.id
        st.rerun()
    # Sin verificación por correo, la cuenta queda activa y el usuario entra de inmediato.
    entrar(cuenta.a_usuario())
