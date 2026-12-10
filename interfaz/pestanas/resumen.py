"""Pestaña Resumen: resume el documento elegido en el idioma, extensión y formato pedidos."""

from datetime import date

import anthropic
import streamlit as st

from configuracion.resumen import (
    IDIOMA_POR_DEFECTO,
    IDIOMAS_RESUMEN,
    PAGINAS_MAXIMAS,
    PAGINAS_MINIMAS,
    PAGINAS_POR_DEFECTO,
)
from configuracion.rutas import obtener_carpeta_documentos
from interfaz.formato import formatear_fecha, nombre_corto_modelo
from nucleo.exportacion.formatos import FORMATOS_DOCUMENTO, exportar_documento
from nucleo.resumen.generador import resumir_documento


def formatear_idioma(codigo):
    """Nombre visible de un idioma.

    Args:
        codigo: Clave de IDIOMAS_RESUMEN.

    Returns:
        str: Nombre del idioma.
    """
    return IDIOMAS_RESUMEN[codigo]


def formatear_formato(clave):
    """Nombre visible de un formato de descarga.

    Args:
        clave: Clave de FORMATOS_DOCUMENTO.

    Returns:
        str: Nombre del formato.
    """
    return FORMATOS_DOCUMENTO[clave].nombre


def dibujar_opciones():
    """Dibuja el formulario con páginas, idioma y formato.

    Returns:
        dict | None: Opciones elegidas si se pulsó Generar; si no, None.
    """
    with st.form("formulario_resumen"):
        with st.container(horizontal=True, gap="medium"):
            paginas = st.number_input(
                "Páginas del resumen",
                min_value=PAGINAS_MINIMAS,
                max_value=PAGINAS_MAXIMAS,
                value=PAGINAS_POR_DEFECTO,
                step=1,
            )
            idioma = st.selectbox(
                "Idioma", list(IDIOMAS_RESUMEN), format_func=formatear_idioma,
                index=list(IDIOMAS_RESUMEN).index(IDIOMA_POR_DEFECTO),
            )
        formato = st.segmented_control(
            "Formato del archivo", list(FORMATOS_DOCUMENTO), format_func=formatear_formato,
            default="pdf", required=True,
        )
        enviado = st.form_submit_button("Generar resumen", type="primary", icon=":material/summarize:")
    if not enviado:
        return None
    return {"paginas": int(paginas), "idioma": idioma, "formato": formato or "pdf"}


def generar_resumen(contexto, opciones):
    """Genera el resumen y su archivo, y los guarda en la sesión.

    Args:
        contexto: Configuración devuelta por el menú lateral.
        opciones: Páginas, idioma y formato elegidos.
    """
    documento = contexto["documento"]
    ruta = obtener_carpeta_documentos(contexto["id_usuario"]) / documento["fuente"]
    idioma = IDIOMAS_RESUMEN[opciones["idioma"]]
    barra = st.progress(0, text="Leyendo y resumiendo el documento…")

    def al_avanzar(hechos, total):
        """Actualiza la barra de progreso."""
        barra.progress(hechos / total, text=f"Resumiendo… ({hechos} de {total})")

    try:
        contenido = resumir_documento(contexto["modelo"], ruta, idioma, opciones["paginas"], al_avanzar)
    except anthropic.APIError as error:
        barra.empty()
        st.error(f"No se pudo generar el resumen: {error.message}", icon=":material/error:")
        return
    barra.empty()
    titulo = f"Resumen de {documento['fuente']}"
    datos = (
        f"{formatear_fecha(date.today())} · {idioma} · {opciones['paginas']} página(s) · "
        f"{nombre_corto_modelo(contexto['modelo'])}"
    )
    st.session_state["resumen_generado"] = {
        "coleccion": documento["coleccion"],
        "titulo": titulo,
        "datos": datos,
        "contenido": contenido,
        "formato": opciones["formato"],
        "archivo": exportar_documento(opciones["formato"], titulo, datos, contenido),
    }


def mostrar_resumen(resumen):
    """Muestra el resumen generado y el botón para descargarlo.

    Args:
        resumen: Resumen guardado en la sesión.
    """
    formato = FORMATOS_DOCUMENTO[resumen["formato"]]
    nombre_base = resumen["titulo"].replace(" ", "_").rsplit(".", 1)[0]
    st.download_button(
        f"Descargar {formato.nombre}",
        data=resumen["archivo"],
        file_name=f"{nombre_base}.{formato.extension}",
        mime=formato.mime,
        icon=formato.icono,
        type="primary",
        on_click="ignore",
        key="descarga_resumen",
    )
    with st.container(border=True):
        st.subheader(resumen["titulo"], anchor=False)
        st.caption(f"*{resumen['datos']}*")
        st.markdown(resumen["contenido"])


def dibujar_pestana_resumen(contexto):
    """Dibuja la pestaña Resumen.

    Args:
        contexto: Configuración devuelta por el menú lateral.
    """
    documento = contexto["documento"]
    if not documento:
        st.info("Elige en el menú lateral el documento que quieres resumir.", icon=":material/folder_open:")
        return
    st.caption(f":material/description: {documento['fuente']} · {documento['paginas']} páginas")
    opciones = dibujar_opciones()
    if opciones:
        generar_resumen(contexto, opciones)
    resumen = st.session_state["resumen_generado"]
    if resumen and resumen["coleccion"] == documento["coleccion"]:
        mostrar_resumen(resumen)
