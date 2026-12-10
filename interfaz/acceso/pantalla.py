"""Pantalla de acceso que se muestra antes de iniciar sesión."""

import streamlit as st

from interfaz.acceso.inicio_sesion import dibujar_inicio_sesion
from interfaz.acceso.recuperacion import dibujar_recuperacion
from interfaz.acceso.registro import dibujar_registro
from interfaz.acceso.verificacion import dibujar_verificacion
from interfaz.componentes.logotipo import dibujar_logotipo


def dibujar_acceso():
    """Dibuja el acceso: confirmación de correo pendiente o las tres pestañas."""
    dibujar_logotipo()
    id_pendiente = st.session_state["verificacion_pendiente"]
    if id_pendiente is not None:
        dibujar_verificacion(id_pendiente)
        return
    pestana_entrar, pestana_registro, pestana_recuperar = st.tabs(
        ["Iniciar sesión", "Crear cuenta", "Recuperar contraseña"]
    )
    with pestana_entrar:
        dibujar_inicio_sesion()
    with pestana_registro:
        dibujar_registro()
    with pestana_recuperar:
        dibujar_recuperacion()
