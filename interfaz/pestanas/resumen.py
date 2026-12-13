"""Pestaña Resumen: sus propios PDF, que se resumen en el idioma, extensión y formato pedidos."""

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
from configuracion.rutas import obtener_carpeta_resumen
from interfaz.estado import CLAVE_DOCUMENTO_RESUMEN
from interfaz.formato import formatear_fecha, nombre_corto_modelo
from nucleo.exportacion.formatos import FORMATOS_DOCUMENTO, exportar_documento
from nucleo.resumen.archivos import (
    contar_paginas_resumen,
    eliminar_pdf_resumen,
    guardar_pdf_resumen,
    listar_pdf_resumen,
)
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


def generar_resumen(contexto, carpeta, nombre_archivo, opciones):
    """Genera el resumen y su archivo, y los guarda en la sesión.

    Args:
        contexto: Configuración devuelta por el menú lateral (se usa el modelo).
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: PDF que se resume.
        opciones: Páginas, idioma y formato elegidos.
    """
    ruta = carpeta / nombre_archivo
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
    titulo = f"Resumen de {nombre_archivo}"
    datos = (
        f"{formatear_fecha(date.today())} · {idioma} · {opciones['paginas']} página(s) · "
        f"{nombre_corto_modelo(contexto['modelo'])}"
    )
    st.session_state["resumen_generado"] = {
        "fuente": nombre_archivo,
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


def descartar_resumen_de(nombre_archivo):
    """Olvida el resumen generado si corresponde a un PDF que cambió o se eliminó.

    Args:
        nombre_archivo: PDF que cambió.
    """
    resumen = st.session_state["resumen_generado"]
    if resumen and resumen["fuente"] == nombre_archivo:
        st.session_state["resumen_generado"] = None


def procesar_cargas_resumen(archivos, carpeta):
    """Guarda los PDF nuevos de la carpeta de resumen.

    Args:
        archivos: Lista de UploadedFile.
        carpeta: Carpeta de resumen del usuario.

    Returns:
        bool: True si se guardó al menos un archivo nuevo.
    """
    hubo_nuevos = False
    for archivo in archivos or []:
        if archivo.file_id in st.session_state["archivos_procesados"]:
            continue
        st.session_state["archivos_procesados"].add(archivo.file_id)
        hubo_nuevos = True
        nombre, reemplazo = guardar_pdf_resumen(carpeta, archivo.name, archivo.getvalue())
        descartar_resumen_de(nombre)
        st.session_state[CLAVE_DOCUMENTO_RESUMEN] = nombre
        if reemplazo:
            st.toast(f"{nombre} se actualizó con la nueva versión", icon=":material/update:")
        else:
            st.toast(f"{nombre} listo para resumir", icon=":material/check_circle:")
    return hubo_nuevos


def dibujar_carga_resumen(carpeta):
    """Dibuja el desplegable para agregar PDF a la carpeta de resumen.

    Args:
        carpeta: Carpeta de resumen del usuario.
    """
    with st.expander("Agregar PDF para resumir", icon=":material/upload_file:"):
        archivos = st.file_uploader(
            "Selecciona uno o varios PDF",
            type=["pdf"],
            accept_multiple_files=True,
            key=f"cargador_resumen_{st.session_state['version_cargador_resumen']}",
            help="Estos PDF son solo para resumir. Si subes otro con el mismo nombre, se actualiza.",
        )
        if procesar_cargas_resumen(archivos, carpeta):
            st.session_state["version_cargador_resumen"] = st.session_state["version_cargador_resumen"] + 1
            st.rerun()


def eliminar_documento_resumen(carpeta, nombre_archivo):
    """Elimina el PDF elegido (callback del botón de confirmación).

    Args:
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: PDF que se elimina.
    """
    eliminar_pdf_resumen(carpeta, nombre_archivo)
    descartar_resumen_de(nombre_archivo)
    st.session_state[CLAVE_DOCUMENTO_RESUMEN] = None
    st.toast(f"{nombre_archivo} se eliminó", icon=":material/delete:")


def dibujar_selector_resumen(carpeta):
    """Dibuja la lista de PDF para resumir y la opción de eliminar el elegido.

    Args:
        carpeta: Carpeta de resumen del usuario.

    Returns:
        str | None: Nombre del PDF elegido.
    """
    nombres = listar_pdf_resumen(carpeta)
    if st.session_state[CLAVE_DOCUMENTO_RESUMEN] not in nombres:
        st.session_state[CLAVE_DOCUMENTO_RESUMEN] = None
    if not nombres:
        st.info("Agrega el PDF que quieres resumir.", icon=":material/upload_file:")
        return None
    elegido = st.pills(
        "Documento para resumir",
        nombres,
        selection_mode="single",
        key=CLAVE_DOCUMENTO_RESUMEN,
    )
    if not elegido:
        st.caption(":material/radio_button_unchecked: Elige el documento que quieres resumir.")
        return None
    with st.container(horizontal=True, gap="small", vertical_alignment="center"):
        st.caption(f":material/description: {elegido} · {contar_paginas_resumen(carpeta, elegido)} páginas")
        with st.popover("Eliminar", icon=":material/delete:", key="popover_eliminar_resumen"):
            st.caption(f"Se borrará **{elegido}** de tus documentos para resumir.")
            st.button(
                "Sí, eliminar",
                icon=":material/delete_forever:",
                on_click=eliminar_documento_resumen,
                args=(carpeta, elegido),
                key="confirmar_eliminar_resumen",
            )
    return elegido


def dibujar_pestana_resumen(contexto):
    """Dibuja la pestaña Resumen, con sus propios documentos.

    Args:
        contexto: Configuración devuelta por el menú lateral (se usa el modelo).
    """
    carpeta = obtener_carpeta_resumen(contexto["id_usuario"])
    st.caption("Sube aquí los PDF que quieres resumir. Son independientes de la biblioteca de preguntas.")
    dibujar_carga_resumen(carpeta)
    nombre_archivo = dibujar_selector_resumen(carpeta)
    if not nombre_archivo:
        return
    opciones = dibujar_opciones()
    if opciones:
        generar_resumen(contexto, carpeta, nombre_archivo, opciones)
    resumen = st.session_state["resumen_generado"]
    if resumen and resumen["fuente"] == nombre_archivo:
        mostrar_resumen(resumen)
