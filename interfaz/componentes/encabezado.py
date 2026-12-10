"""Encabezado del área principal, al estilo de un artículo."""

from datetime import date

import streamlit as st

from configuracion.parametros import NOMBRE_APLICACION
from interfaz.formato import formatear_fecha, nombre_corto_modelo


def mostrar_etiqueta(asistente, documento):
    """Muestra la etiqueta de categoría: la especialidad del documento elegido.

    Args:
        asistente: Asistente virtual adaptado al documento.
        documento: Perfil del documento elegido o None.
    """
    etiqueta = asistente["especialidad"].upper() if documento else "ASISTENTE VIRTUAL"
    st.badge(etiqueta, icon=asistente["icono_especialidad"], color="violet")


def mostrar_linea_autor(asistente, nombre_modelo):
    """Muestra en cursiva la fecha, el asistente y el modelo.

    Args:
        asistente: Asistente virtual adaptado al documento.
        nombre_modelo: Identificador del modelo activo.
    """
    st.caption(
        f"*{formatear_fecha(date.today())} · {asistente['nombre']} con "
        f"{nombre_corto_modelo(nombre_modelo)}*"
    )


def mostrar_resumen(documento):
    """Muestra el párrafo "En resumen" según haya o no documento elegido.

    Args:
        documento: Perfil del documento elegido o None.
    """
    if documento:
        texto = (
            f"**En resumen:** trabajas con *{documento['fuente']}*. El asistente responde "
            "solo con lo que dice el documento y cita las páginas."
        )
    else:
        texto = (
            "**En resumen:** carga tus manuales PDF en la biblioteca, elige uno y pregúntale "
            "lo que necesites. El asistente responde solo con su contenido y cita las páginas."
        )
    st.markdown(texto)


def mostrar_encabezado(asistente, documento, nombre_modelo):
    """Dibuja la etiqueta, el título, la línea de autor y el resumen.

    Args:
        asistente: Asistente virtual adaptado al documento.
        documento: Perfil del documento elegido o None.
        nombre_modelo: Identificador del modelo activo.
    """
    mostrar_etiqueta(asistente, documento)
    st.title(NOMBRE_APLICACION, anchor=False)
    mostrar_linea_autor(asistente, nombre_modelo)
    mostrar_resumen(documento)
