"""Elige el enviador de correos y muestra los códigos de prueba en pantalla."""

import re

import streamlit as st

from configuracion.correo import MOSTRAR_CODIGO_SIN_CORREO
from nucleo.usuarios.correo import EnviadorPantalla, crear_enviador

HOSTS_LOCALES = ("localhost", "127.0.0.1", "[::1]")


def es_equipo_local():
    """Indica si la aplicación se está usando desde el mismo equipo.

    Returns:
        bool: True si el navegador entra por localhost.
    """
    host = st.context.headers.get("Host", "")
    nombre = host.rsplit(":", 1)[0] if not host.startswith("[") else host.split("]")[0] + "]"
    return nombre in HOSTS_LOCALES


def obtener_enviador():
    """Crea el enviador de correos de esta operación.

    Mostrar los códigos en pantalla solo se permite si está activado en
    configuracion/correo.py y la app se usa desde el propio equipo.

    Returns:
        EnviadorCorreo: Enviador SMTP o en pantalla.

    Raises:
        ErrorCuenta: Si no hay forma de enviar correos.
    """
    return crear_enviador(MOSTRAR_CODIGO_SIN_CORREO and es_equipo_local())


def guardar_codigo_de_prueba(enviador):
    """Si el correo se "envió" en pantalla, guarda el código para mostrarlo.

    Args:
        enviador: Enviador usado en la operación.
    """
    if not isinstance(enviador, EnviadorPantalla) or not enviador.mensajes:
        return
    coincidencia = re.search(r"\d{4,}", enviador.mensajes[-1]["texto"])
    if coincidencia:
        st.session_state["codigo_en_pantalla"] = coincidencia.group(0)


def mostrar_codigo_de_prueba():
    """Muestra el código de prueba guardado (solo sin servidor de correo, en local)."""
    codigo = st.session_state["codigo_en_pantalla"]
    if codigo:
        st.info(
            f"Modo de prueba sin servidor de correo. Tu código es **{codigo}**",
            icon=":material/science:",
        )
