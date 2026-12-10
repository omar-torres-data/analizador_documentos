"""Pestaña Ficha técnica: matriz bibliográfica de una colección de PDF con nombre."""

import anthropic
import streamlit as st

from configuracion.ficha_tecnica import (
    COLUMNAS_MATRIZ,
    LONGITUD_MAXIMA_NOMBRE_COLECCION,
    MAXIMO_ARCHIVOS_COLECCION,
    NOMBRE_ARCHIVO_EXCEL,
)
from configuracion.rutas import obtener_carpeta_coleccion_bibliografica
from nucleo.exportacion.excel_ficha import generar_excel_fichas
from nucleo.ficha.coleccion_bibliografica import (
    crear_coleccion,
    descartar_matriz,
    existe_coleccion,
    guardar_archivo,
    guardar_matriz,
    leer_matriz,
    leer_nombre,
    listar_archivos,
    nombre_para_archivo,
    quitar_archivo,
    renombrar_coleccion,
    vaciar_coleccion,
)
from nucleo.ficha.extractor import extraer_ficha, ficha_vacia

MIME_EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
COLUMNAS_VISTA_PREVIA = ("archivo", "titulo", "autores", "fecha_publicacion", "tipo_documento", "doi")


# ── Acciones (callbacks) ──


def olvidar_resultados(carpeta):
    """Descarta la matriz generada: deja de corresponder a la colección.

    Args:
        carpeta: Carpeta de la colección.
    """
    descartar_matriz(carpeta, NOMBRE_ARCHIVO_EXCEL)
    st.session_state["fichas"] = []


def nueva_matriz(carpeta):
    """Borra la colección actual y su matriz para empezar otra.

    Args:
        carpeta: Carpeta de la colección.
    """
    vaciar_coleccion(carpeta)
    st.session_state["fichas"] = []
    st.session_state["version_cargador_coleccion"] = st.session_state["version_cargador_coleccion"] + 1


def quitar_documento(carpeta, nombre_archivo):
    """Quita un documento de la colección.

    Args:
        carpeta: Carpeta de la colección.
        nombre_archivo: Nombre del PDF.
    """
    quitar_archivo(carpeta, nombre_archivo)
    olvidar_resultados(carpeta)


# ── Pasos de la pestaña ──


def validar_nombre(nombre):
    """Revisa el nombre de la colección.

    Args:
        nombre: Nombre escrito por el usuario.

    Returns:
        str | None: Mensaje de error, o None si es válido.
    """
    if not nombre.strip():
        return "Escribe un nombre para la colección."
    if len(nombre.strip()) > LONGITUD_MAXIMA_NOMBRE_COLECCION:
        return f"El nombre admite hasta {LONGITUD_MAXIMA_NOMBRE_COLECCION} caracteres."
    return None


def dibujar_creacion(carpeta):
    """Paso 1: pedir el nombre y crear la colección.

    Args:
        carpeta: Carpeta de la colección.
    """
    with st.form("formulario_crear_coleccion"):
        nombre = st.text_input(
            "Nombre de la colección",
            placeholder="Por ejemplo: Revisión sistemática 2026",
            max_chars=LONGITUD_MAXIMA_NOMBRE_COLECCION,
            key="nombre_coleccion_nueva",
        )
        enviado = st.form_submit_button("Crear colección", type="primary", icon=":material/create_new_folder:")
    if not enviado:
        return
    error = validar_nombre(nombre)
    if error:
        st.error(error, icon=":material/error:")
        return
    crear_coleccion(carpeta, nombre)
    st.rerun()


def dibujar_titulo(carpeta, nombre):
    """Muestra el nombre de la colección y la opción de cambiarlo.

    Args:
        carpeta: Carpeta de la colección.
        nombre: Nombre actual.
    """
    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader(f":material/folder_copy: {nombre}", anchor=False)
        with st.popover("Renombrar", icon=":material/edit:", type="tertiary", key="popover_renombrar"):
            with st.form("formulario_renombrar", border=False):
                nuevo = st.text_input(
                    "Nombre nuevo", value=nombre, max_chars=LONGITUD_MAXIMA_NOMBRE_COLECCION,
                    key="nombre_coleccion_cambio",
                )
                enviado = st.form_submit_button("Guardar", type="primary")
            if enviado:
                error = validar_nombre(nuevo)
                if error:
                    st.error(error, icon=":material/error:")
                else:
                    renombrar_coleccion(carpeta, nuevo)
                    st.rerun()


def recibir_archivos(carpeta, cantidad_actual):
    """Dibuja el cargador y guarda en la colección los PDF subidos.

    Args:
        carpeta: Carpeta de la colección.
        cantidad_actual: Documentos que ya tiene la colección.
    """
    archivos = st.file_uploader(
        "Agrega PDF a la colección",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"cargador_coleccion_{st.session_state['version_cargador_coleccion']}",
        help=f"Hasta {MAXIMO_ARCHIVOS_COLECCION} documentos. Quedan guardados hasta que los quites.",
    )
    if not archivos:
        return
    disponibles = max(MAXIMO_ARCHIVOS_COLECCION - cantidad_actual, 0)
    for archivo in archivos[:disponibles]:
        guardar_archivo(carpeta, archivo.name, archivo.getvalue())
    if len(archivos) > disponibles:
        st.toast(f"La colección admite hasta {MAXIMO_ARCHIVOS_COLECCION} documentos.", icon=":material/warning:")
    olvidar_resultados(carpeta)
    # Vacía el cargador: los archivos ya están en la colección.
    st.session_state["version_cargador_coleccion"] = st.session_state["version_cargador_coleccion"] + 1
    st.rerun()


def mostrar_documentos(carpeta, archivos):
    """Muestra en un desplegable los documentos, cada uno con su botón para quitarlo.

    Args:
        carpeta: Carpeta de la colección.
        archivos: Rutas de los PDF.
    """
    with st.expander(f"Documentos · {len(archivos)}", icon=":material/description:"):
        for ruta in archivos:
            with st.container(horizontal=True, vertical_alignment="center"):
                st.caption(f":material/picture_as_pdf: {ruta.name}", width="stretch")
                st.button(
                    "Quitar",
                    icon=":material/close:",
                    type="tertiary",
                    help=f"Quitar {ruta.name} de la colección",
                    key=f"quitar_{ruta.name}",
                    on_click=quitar_documento,
                    args=(carpeta, ruta.name),
                )


def analizar_coleccion(carpeta, archivos, nombre_modelo):
    """Extrae la ficha de cada PDF mostrando el progreso, y guarda el Excel.

    Args:
        carpeta: Carpeta de la colección.
        archivos: Rutas de los PDF.
        nombre_modelo: Identificador del modelo de Claude.
    """
    fichas = []
    barra = st.progress(0, text="Analizando la colección…")
    for indice, ruta in enumerate(archivos):
        barra.progress(indice / len(archivos), text=f"Analizando {ruta.name} ({indice + 1} de {len(archivos)})")
        try:
            fichas.append(extraer_ficha(ruta, nombre_modelo))
        except anthropic.APIError as error:
            fichas.append(ficha_vacia(ruta.name, "", f"No se pudo analizar: {error.message}"))
    barra.empty()
    st.session_state["fichas"] = fichas
    guardar_matriz(carpeta, NOMBRE_ARCHIVO_EXCEL, generar_excel_fichas(fichas))


def construir_vista_previa(fichas):
    """Tabla resumida de las fichas para mostrar en pantalla.

    Args:
        fichas: Fichas técnicas.

    Returns:
        list[dict]: Filas con los encabezados visibles.
    """
    filas = []
    for ficha in fichas:
        fila = {}
        for clave in COLUMNAS_VISTA_PREVIA:
            fila[COLUMNAS_MATRIZ[clave][0]] = ficha.get(clave, "")
        filas.append(fila)
    return filas


def mostrar_resultado(excel, nombre):
    """Muestra la descarga del Excel guardado y, si está en la sesión, una vista previa.

    Args:
        excel: Bytes del Excel guardado.
        nombre: Nombre de la colección (se usa en el nombre del archivo).
    """
    st.download_button(
        "Descargar matriz en Excel",
        data=excel,
        file_name=f"matriz_{nombre_para_archivo(nombre)}.xlsx",
        mime=MIME_EXCEL,
        icon=":material/table_view:",
        type="primary",
        on_click="ignore",
        key="descarga_matriz",
    )
    fichas = st.session_state["fichas"]
    if fichas:
        st.caption(f"{len(fichas)} documentos analizados. El Excel incluye las hojas Referencias y Enlaces.")
        st.dataframe(construir_vista_previa(fichas), hide_index=True)


def dibujar_acciones(carpeta, archivos, nombre_modelo):
    """Botones para generar la matriz y para empezar una nueva.

    Args:
        carpeta: Carpeta de la colección.
        archivos: Rutas de los PDF.
        nombre_modelo: Identificador del modelo de Claude.
    """
    with st.container(horizontal=True, gap="small"):
        analizar = st.button(
            "Generar matriz bibliográfica", type="primary", icon=":material/play_arrow:", disabled=not archivos
        )
        with st.popover("Nueva matriz", icon=":material/restart_alt:", key="popover_nueva_matriz"):
            st.caption("Se borrarán los documentos de esta colección y su matriz. Tu biblioteca no cambia.")
            st.button(
                "Sí, borrar y empezar otra",
                icon=":material/delete:",
                on_click=nueva_matriz,
                args=(carpeta,),
                key="confirmar_nueva_matriz",
            )
    if analizar:
        analizar_coleccion(carpeta, archivos, nombre_modelo)


def dibujar_pestana_ficha_tecnica(contexto):
    """Dibuja la pestaña Ficha técnica.

    Args:
        contexto: Configuración devuelta por el menú lateral.
    """
    carpeta = obtener_carpeta_coleccion_bibliografica(contexto["id_usuario"])
    st.caption(
        "Crea una colección, agrégale documentos y obtén su matriz bibliográfica: título, autores, "
        "fecha, tipo, DOI, enlaces, referencias y más."
    )
    if not existe_coleccion(carpeta):
        dibujar_creacion(carpeta)
        return

    nombre = leer_nombre(carpeta)
    archivos = listar_archivos(carpeta)
    dibujar_titulo(carpeta, nombre)
    recibir_archivos(carpeta, len(archivos))
    if archivos:
        mostrar_documentos(carpeta, archivos)
    dibujar_acciones(carpeta, archivos, contexto["modelo"])
    excel = leer_matriz(carpeta, NOMBRE_ARCHIVO_EXCEL)
    if excel:
        mostrar_resultado(excel, nombre)
