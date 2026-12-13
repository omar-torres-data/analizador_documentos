"""Pestaña Resumen y traducción: sus propios PDF, que se resumen o traducen por selecciones o por chat."""

from datetime import date

import anthropic
import streamlit as st

from configuracion.resumen import (
    IDIOMA_POR_DEFECTO,
    IDIOMAS_RESUMEN,
    LONGITUD_MAXIMA_PEDIDO,
    PAGINAS_MAXIMAS,
    PAGINAS_MINIMAS,
    PAGINAS_POR_DEFECTO,
    TAREA_POR_DEFECTO,
    TAREAS,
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
from nucleo.resumen.interprete import combinar_opciones, interpretar_pedido
from nucleo.resumen.traductor import traducir_documento

# Claves de las selecciones, para usarlas como valores por defecto de los pedidos por chat.
CLAVE_TAREA = "resumen_tarea"
CLAVE_PAGINAS = "resumen_paginas"
CLAVE_IDIOMA = "resumen_idioma"
CLAVE_FORMATO = "resumen_formato"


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


def formatear_tarea(clave):
    """Nombre visible de una tarea.

    Args:
        clave: Clave de TAREAS.

    Returns:
        str: Nombre de la tarea.
    """
    return TAREAS[clave]


def leer_selecciones():
    """Opciones elegidas en las selecciones (o sus valores por defecto).

    Returns:
        dict: Claves tarea, idioma, paginas y formato.
    """
    return {
        "tarea": st.session_state.get(CLAVE_TAREA) or TAREA_POR_DEFECTO,
        "idioma": st.session_state.get(CLAVE_IDIOMA) or IDIOMA_POR_DEFECTO,
        "paginas": int(st.session_state.get(CLAVE_PAGINAS) or PAGINAS_POR_DEFECTO),
        "formato": st.session_state.get(CLAVE_FORMATO) or "pdf",
    }


def dibujar_opciones():
    """Dibuja el formulario con la tarea, las páginas, el idioma y el formato.

    Returns:
        dict | None: Opciones elegidas si se pulsó Generar; si no, None.
    """
    with st.form("formulario_resumen"):
        st.segmented_control(
            "Tarea", list(TAREAS), format_func=formatear_tarea,
            default=TAREA_POR_DEFECTO, required=True, key=CLAVE_TAREA,
        )
        with st.container(horizontal=True, gap="medium"):
            st.number_input(
                "Páginas del resumen",
                min_value=PAGINAS_MINIMAS,
                max_value=PAGINAS_MAXIMAS,
                value=PAGINAS_POR_DEFECTO,
                step=1,
                help="Solo para el resumen. La traducción completa incluye todo el documento.",
                key=CLAVE_PAGINAS,
            )
            st.selectbox(
                "Idioma", list(IDIOMAS_RESUMEN), format_func=formatear_idioma,
                index=list(IDIOMAS_RESUMEN).index(IDIOMA_POR_DEFECTO), key=CLAVE_IDIOMA,
            )
        st.segmented_control(
            "Formato del archivo", list(FORMATOS_DOCUMENTO), format_func=formatear_formato,
            default="pdf", required=True, key=CLAVE_FORMATO,
        )
        enviado = st.form_submit_button("Generar", type="primary", icon=":material/play_arrow:")
    if not enviado:
        return None
    opciones = leer_selecciones()
    opciones["indicaciones"] = ""
    opciones["pagina_inicial"] = None
    opciones["pagina_final"] = None
    return opciones


def describir_rango(opciones):
    """Texto del rango de páginas del original, si se pidió uno.

    Args:
        opciones: Opciones de la tarea.

    Returns:
        str: Por ejemplo "páginas 3 a 7" o "página 8"; vacío si es todo el documento.
    """
    inicial = opciones["pagina_inicial"]
    final = opciones["pagina_final"]
    if inicial is None and final is None:
        return ""
    if inicial is not None and inicial == final:
        return f"página {inicial}"
    return f"páginas {inicial or 1} a {final or 'el final'}"


def describir_opciones(opciones):
    """Resume en una línea lo que se va a hacer.

    Args:
        opciones: Opciones de la tarea.

    Returns:
        str: Por ejemplo "Traducción completa · Inglés · Word".
    """
    partes = [TAREAS[opciones["tarea"]]]
    if opciones["tarea"] == "resumen":
        partes.append(f"{opciones['paginas']} página(s)")
    partes.append(IDIOMAS_RESUMEN[opciones["idioma"]])
    partes.append(FORMATOS_DOCUMENTO[opciones["formato"]].nombre)
    rango = describir_rango(opciones)
    if rango:
        partes.append(rango)
    if opciones["indicaciones"]:
        partes.append(f"indicaciones: {opciones['indicaciones']}")
    return " · ".join(partes)


def ejecutar_tarea(contexto, carpeta, nombre_archivo, opciones):
    """Resume o traduce el documento y guarda el resultado en la sesión.

    Args:
        contexto: Configuración devuelta por el menú lateral (se usa el modelo).
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: PDF elegido.
        opciones: Opciones de la tarea (selecciones o chat).
    """
    ruta = carpeta / nombre_archivo
    idioma = IDIOMAS_RESUMEN[opciones["idioma"]]
    es_traduccion = opciones["tarea"] == "traduccion"
    accion = "Traduciendo" if es_traduccion else "Resumiendo"
    barra = st.progress(0, text=f"{accion} el documento…")

    def al_avanzar(hechos, total):
        """Actualiza la barra de progreso."""
        unidad = "páginas" if es_traduccion else "partes"
        barra.progress(hechos / total, text=f"{accion}… ({hechos} de {total} {unidad})")

    try:
        if es_traduccion:
            contenido = traducir_documento(
                contexto["modelo"], ruta, idioma, al_avanzar,
                opciones["indicaciones"], opciones["pagina_inicial"], opciones["pagina_final"],
            )
        else:
            contenido = resumir_documento(
                contexto["modelo"], ruta, idioma, opciones["paginas"], al_avanzar,
                opciones["indicaciones"], opciones["pagina_inicial"], opciones["pagina_final"],
            )
    except anthropic.APIError as error:
        barra.empty()
        st.error(f"No se pudo completar la tarea: {error.message}", icon=":material/error:")
        return
    barra.empty()
    if not contenido:
        st.error(
            "El documento no tiene texto digital en esas páginas (parece escaneado). "
            "Aplica OCR al PDF y vuelve a subirlo.",
            icon=":material/error:",
        )
        return
    titulo = f"{'Traducción' if es_traduccion else 'Resumen'} de {nombre_archivo}"
    datos = f"{formatear_fecha(date.today())} · {describir_opciones(opciones)} · {nombre_corto_modelo(contexto['modelo'])}"
    st.session_state["resumen_generado"] = {
        "fuente": nombre_archivo,
        "titulo": titulo,
        "datos": datos,
        "contenido": contenido,
        "formato": opciones["formato"],
        "archivo": exportar_documento(opciones["formato"], titulo, datos, contenido),
    }


def atender_pedido(contexto, carpeta, nombre_archivo, pedido):
    """Interpreta lo escrito en el chat y, si es posible, ejecuta la tarea.

    Args:
        contexto: Configuración devuelta por el menú lateral (se usa el modelo).
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: PDF elegido.
        pedido: Texto escrito por el usuario.
    """
    paginas_documento = contar_paginas_resumen(carpeta, nombre_archivo)
    try:
        with st.spinner("Entendiendo tu pedido…"):
            entendido = interpretar_pedido(contexto["modelo"], pedido, nombre_archivo, paginas_documento)
    except anthropic.APIError as error:
        st.error(f"No se pudo interpretar el pedido: {error.message}", icon=":material/error:")
        return
    if not entendido.es_posible:
        st.warning(entendido.mensaje or "Aquí puedo resumir o traducir el documento.", icon=":material/info:")
        return
    opciones = combinar_opciones(entendido, leer_selecciones(), paginas_documento)
    st.info(f"**Entendí:** {describir_opciones(opciones)}", icon=":material/task_alt:")
    ejecutar_tarea(contexto, carpeta, nombre_archivo, opciones)


def mostrar_resumen(resumen):
    """Muestra el resumen o la traducción generada y el botón para descargarla.

    Args:
        resumen: Resultado guardado en la sesión.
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
    with st.expander("Agregar PDF", icon=":material/upload_file:"):
        archivos = st.file_uploader(
            "Selecciona uno o varios PDF",
            type=["pdf"],
            accept_multiple_files=True,
            key=f"cargador_resumen_{st.session_state['version_cargador_resumen']}",
            help="Estos PDF son solo para resumir o traducir. Si subes otro con el mismo nombre, se actualiza.",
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
        st.info("Agrega el PDF que quieres resumir o traducir.", icon=":material/upload_file:")
        return None
    elegido = st.pills(
        "Documento para resumir o traducir",
        nombres,
        selection_mode="single",
        key=CLAVE_DOCUMENTO_RESUMEN,
    )
    if not elegido:
        st.caption(":material/radio_button_unchecked: Elige el documento que quieres resumir o traducir.")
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
    """Dibuja la pestaña Resumen y traducción, con sus propios documentos.

    Args:
        contexto: Configuración devuelta por el menú lateral (se usa el modelo).
    """
    carpeta = obtener_carpeta_resumen(contexto["id_usuario"])
    st.caption("Sube aquí los PDF que quieres resumir o traducir. Son independientes de la biblioteca de preguntas.")
    dibujar_carga_resumen(carpeta)
    nombre_archivo = dibujar_selector_resumen(carpeta)
    if not nombre_archivo:
        return
    opciones = dibujar_opciones()
    pedido = st.chat_input(
        "Dime qué hacer con el documento… (por ejemplo: tradúcelo completo al inglés en Word)",
        max_chars=LONGITUD_MAXIMA_PEDIDO,
        key="chat_resumen",
    )
    if opciones:
        ejecutar_tarea(contexto, carpeta, nombre_archivo, opciones)
    elif pedido:
        st.chat_message("user", avatar=":material/person:").write(pedido)
        atender_pedido(contexto, carpeta, nombre_archivo, pedido)
    resultado = st.session_state["resumen_generado"]
    if resultado and resultado["fuente"] == nombre_archivo:
        mostrar_resumen(resultado)
