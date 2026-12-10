"""Avisos del área principal: entorno incompleto, advertencias y estado vacío."""

import streamlit as st

from configuracion.parametros import NOMBRE_APLICACION
from nucleo.exportacion.pdf_respuesta import formatear_fuentes


def mostrar_falta_entorno(faltantes):
    """Muestra qué variables de entorno faltan y cómo definirlas.

    Args:
        faltantes: Pares (nombre, descripción) de las variables que faltan.
    """
    st.title(NOMBRE_APLICACION, anchor=False)
    lineas = []
    for nombre, descripcion in faltantes:
        lineas.append(f"- `{nombre}`: {descripcion}")
    st.error(
        "Define estas claves y vuelve a iniciar la aplicación:\n\n" + "\n".join(lineas),
        title="Faltan claves de acceso",
        icon=":material/key_off:",
    )
    st.markdown("**En Streamlit Community Cloud:** *Manage app → Settings → Secrets*, sin secciones:")
    st.code('ANTHROPIC_API_KEY = "<tu-clave>"', language="toml")
    st.markdown("**En tu equipo (Windows):** luego abre una terminal nueva.")
    st.code('setx ANTHROPIC_API_KEY "<tu-clave>"', language="powershell")


def mostrar_advertencia(asistente):
    """Muestra la advertencia profesional de la especialidad, si la tiene.

    Args:
        asistente: Asistente virtual adaptado al documento.
    """
    if asistente["advertencia"]:
        st.warning(asistente["advertencia"], icon=":material/health_and_safety:")


def mostrar_estado_vacio():
    """Explica cómo empezar cuando no hay documento elegido."""
    st.info(
        "1. Carga uno o varios PDF en la **biblioteca** del menú lateral.\n"
        "2. Elige el documento que quieres consultar.\n"
        "3. Escribe tu pregunta.",
        title="Empieza eligiendo un documento",
        icon=":material/upload_file:",
    )


def mostrar_fuentes(fuentes):
    """Muestra en texto pequeño las páginas consultadas para una respuesta.

    Args:
        fuentes: Lista de {fuente, pagina}.
    """
    if not fuentes:
        return
    st.caption(":material/menu_book: Páginas consultadas: " + " · ".join(formatear_fuentes(fuentes)))
