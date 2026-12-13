"""Sección Biblioteca: cargar, reemplazar y eliminar los PDF del usuario."""

import uuid

import anthropic
import streamlit as st
import voyageai.error

from configuracion.modelos import MODELO_CLASIFICADOR, OPCIONES_EMBEDDINGS, obtener_modelo_embeddings
from configuracion.rutas import obtener_carpeta_preguntas
from interfaz.barra_lateral.ajustes import proveedor_actual
from interfaz.estado import CLAVE_DOCUMENTO, limpiar_avisos, notificar, registrar_aviso
from interfaz.recursos import obtener_cliente_chroma, obtener_embeddings, obtener_modelo, invalidar_bm25
from nucleo.documentos.almacen import listar_documentos
from nucleo.documentos.indexador import ESTADO_ESCANEADO, ESTADO_EXISTENTE, ESTADO_INDEXADO, indexar_documento
from nucleo.documentos.mantenimiento import buscar_version_anterior, eliminar_documento


def obtener_clientes_chroma(id_usuario):
    """Clientes de Chroma del usuario en todos los modos de vectorización.

    Args:
        id_usuario: Dueño de la biblioteca.

    Returns:
        list: Un cliente por modo ("local" y "voyage").
    """
    clientes = []
    for proveedor in OPCIONES_EMBEDDINGS:
        clientes.append(obtener_cliente_chroma(id_usuario, proveedor))
    return clientes


def actualizar_indices(id_usuario, nombre_coleccion):
    """Descarta los índices en memoria de un documento que cambió.

    Así ninguna búsqueda usa fragmentos de una versión anterior: el índice BM25
    se vuelve a crear y el agente se arma de nuevo en la siguiente pregunta.

    Args:
        id_usuario: Dueño de la biblioteca.
        nombre_coleccion: Colección del documento indexado, reemplazado o eliminado.
    """
    for proveedor in OPCIONES_EMBEDDINGS:
        invalidar_bm25(id_usuario, proveedor, nombre_coleccion)
    st.session_state["agente"] = None


def indexar_archivo(nombre_archivo, contenido, id_usuario):
    """Indexa un PDF en la biblioteca del usuario.

    Args:
        nombre_archivo: Nombre del PDF.
        contenido: Bytes del PDF.
        id_usuario: Dueño de la biblioteca.

    Returns:
        dict: Resultado de indexar_documento.
    """
    proveedor = proveedor_actual()
    return indexar_documento(
        nombre_archivo,
        contenido,
        obtener_cliente_chroma(id_usuario, proveedor),
        obtener_embeddings(proveedor),
        obtener_modelo(MODELO_CLASIFICADOR),
        obtener_carpeta_preguntas(id_usuario),
        obtener_modelo_embeddings(proveedor),
    )


def informar_resultado(resultado, estado):
    """Actualiza el indicador de progreso y deja una notificación según el resultado.

    Args:
        resultado: Resultado de indexar_documento.
        estado: Contenedor de st.status del archivo.
    """
    if resultado["estado"] == ESTADO_ESCANEADO:
        estado.update(label=f"{resultado['fuente']}: sin texto digital", state="error")
        registrar_aviso(
            f"{resultado['fuente']} no tiene texto digital (parece escaneado) y no se indexó. "
            "Aplica OCR al PDF y vuelve a cargarlo."
        )
        return
    # El documento recién cargado queda elegido.
    st.session_state[CLAVE_DOCUMENTO] = resultado["coleccion"]
    if resultado["estado"] == ESTADO_EXISTENTE:
        estado.update(label=f"{resultado['fuente']} ya estaba indexado", state="complete")
        notificar(f"{resultado['fuente']} ya estaba en tu biblioteca")
    else:
        estado.update(label=f"{resultado['fuente']} indexado", state="complete")
        notificar(f"{resultado['fuente']} listo para consultar")


def procesar_archivo(nombre_archivo, contenido, id_usuario):
    """Indexa un archivo mostrando su progreso y registra los errores como avisos.

    Args:
        nombre_archivo: Nombre del PDF.
        contenido: Bytes del PDF.
        id_usuario: Dueño de la biblioteca.
    """
    with st.status(f"Procesando {nombre_archivo}", expanded=False) as estado:
        try:
            resultado = indexar_archivo(nombre_archivo, contenido, id_usuario)
        except anthropic.APIError as error:
            estado.update(label=f"Error con {nombre_archivo}", state="error")
            registrar_aviso(f"No se pudo clasificar {nombre_archivo}: {error.message}")
            return
        except voyageai.error.RateLimitError:
            estado.update(label=f"Límite de Voyage AI con {nombre_archivo}", state="error")
            registrar_aviso(
                f"No se pudo vectorizar {nombre_archivo} por el límite de solicitudes de Voyage AI. "
                "Espera un minuto y vuelve a cargarlo."
            )
            return
        except voyageai.error.VoyageError as error:
            estado.update(label=f"Error con {nombre_archivo}", state="error")
            registrar_aviso(f"No se pudo vectorizar {nombre_archivo}: {error}")
            return
        if resultado["estado"] == ESTADO_INDEXADO:
            actualizar_indices(id_usuario, resultado["coleccion"])
        informar_resultado(resultado, estado)


def procesar_cargas(archivos, id_usuario):
    """Procesa solo los archivos que no se han procesado en esta sesión.

    Si un archivo tiene el mismo nombre que otro de la biblioteca y su contenido
    es distinto, no se indexa todavía: queda pendiente hasta que el usuario
    decida si reemplaza la versión anterior.

    Args:
        archivos: Lista de UploadedFile.
        id_usuario: Dueño de la biblioteca.

    Returns:
        bool: True si se procesó al menos un archivo nuevo.
    """
    carpeta = obtener_carpeta_preguntas(id_usuario)
    hubo_nuevos = False
    for archivo in archivos or []:
        if archivo.file_id in st.session_state["archivos_procesados"]:
            continue
        st.session_state["archivos_procesados"].add(archivo.file_id)
        hubo_nuevos = True
        contenido = archivo.getvalue()
        anterior = buscar_version_anterior(archivo.name, contenido, carpeta)
        if anterior is None:
            procesar_archivo(archivo.name, contenido, id_usuario)
            continue
        st.session_state["reemplazos_pendientes"].append(
            {"id": uuid.uuid4().hex, "nombre": archivo.name, "contenido": contenido, "anterior": anterior}
        )
    return hubo_nuevos


def dibujar_carga(id_usuario):
    """Dibuja el desplegable para agregar PDF.

    Después de procesar, el cargador cambia de clave para vaciar su lista.

    Args:
        id_usuario: Dueño de la biblioteca.
    """
    with st.expander("Agregar PDF", icon=":material/upload_file:"):
        archivos = st.file_uploader(
            "Selecciona uno o varios PDF",
            type=["pdf"],
            accept_multiple_files=True,
            key=f"cargador_pdf_{st.session_state['version_cargador']}",
            help=(
                "Cada documento se indexa una sola vez y queda guardado en tu biblioteca. "
                "Si subes una versión nueva con el mismo nombre, podrás reemplazar la anterior."
            ),
        )
        if procesar_cargas(archivos, id_usuario):
            st.session_state["version_cargador"] = st.session_state["version_cargador"] + 1
            st.rerun()


def quitar_pendiente(id_pendiente):
    """Saca de la lista un reemplazo pendiente.

    Args:
        id_pendiente: Identificador del reemplazo.
    """
    restantes = []
    for pendiente in st.session_state["reemplazos_pendientes"]:
        if pendiente["id"] != id_pendiente:
            restantes.append(pendiente)
    st.session_state["reemplazos_pendientes"] = restantes


def reemplazar_documento(pendiente, id_usuario):
    """Elimina la versión anterior del documento e indexa la nueva con el mismo nombre.

    Args:
        pendiente: Reemplazo pendiente (nombre, contenido y versión anterior).
        id_usuario: Dueño de la biblioteca.
    """
    anterior = pendiente["anterior"]
    eliminar_documento(
        obtener_clientes_chroma(id_usuario),
        obtener_carpeta_preguntas(id_usuario),
        anterior["fuente"],
        anterior["coleccion"],
    )
    actualizar_indices(id_usuario, anterior["coleccion"])
    procesar_archivo(pendiente["nombre"], pendiente["contenido"], id_usuario)


def dibujar_reemplazo(pendiente, id_usuario):
    """Pregunta qué hacer con una versión nueva de un documento de la biblioteca.

    Args:
        pendiente: Reemplazo pendiente.
        id_usuario: Dueño de la biblioteca.
    """
    st.warning(
        f"**{pendiente['anterior']['fuente']}** ya está en tu biblioteca con otro contenido. "
        "¿Reemplazarlo por la nueva versión?",
        icon=":material/update:",
    )
    with st.container(horizontal=True, gap="small"):
        reemplazar = st.button("Reemplazar", type="primary", key=f"reemplazar_{pendiente['id']}")
        guardar_aparte = st.button("Guardar como otro", key=f"guardar_aparte_{pendiente['id']}")
        cancelar = st.button("Cancelar", type="tertiary", key=f"cancelar_reemplazo_{pendiente['id']}")
    if not (reemplazar or guardar_aparte or cancelar):
        return
    quitar_pendiente(pendiente["id"])
    if reemplazar:
        reemplazar_documento(pendiente, id_usuario)
    elif guardar_aparte:
        procesar_archivo(pendiente["nombre"], pendiente["contenido"], id_usuario)
    st.rerun()


def dibujar_reemplazos_pendientes(id_usuario):
    """Muestra las versiones nuevas que esperan la decisión del usuario.

    Args:
        id_usuario: Dueño de la biblioteca.
    """
    for pendiente in st.session_state["reemplazos_pendientes"]:
        dibujar_reemplazo(pendiente, id_usuario)


def eliminar_de_biblioteca(id_usuario, documento):
    """Elimina el documento elegido (callback del botón de confirmación).

    Args:
        id_usuario: Dueño de la biblioteca.
        documento: Perfil del documento.
    """
    eliminar_documento(
        obtener_clientes_chroma(id_usuario),
        obtener_carpeta_preguntas(id_usuario),
        documento["fuente"],
        documento["coleccion"],
    )
    actualizar_indices(id_usuario, documento["coleccion"])
    st.session_state[CLAVE_DOCUMENTO] = None
    notificar(f"{documento['fuente']} se eliminó de tu biblioteca")


def dibujar_eliminacion(id_usuario, documento):
    """Dibuja la opción para eliminar el documento elegido, con confirmación.

    Args:
        id_usuario: Dueño de la biblioteca.
        documento: Perfil del documento elegido.
    """
    with st.popover("Eliminar documento", icon=":material/delete:", key="popover_eliminar_documento"):
        st.markdown(
            f":small[Se borrarán **{documento['fuente']}** y sus índices de búsqueda. "
            "Esta acción no se puede deshacer.]"
        )
        st.button(
            "Sí, eliminar",
            icon=":material/delete_forever:",
            on_click=eliminar_de_biblioteca,
            args=(id_usuario, documento),
            key="confirmar_eliminar_documento",
        )


def mostrar_avisos():
    """Muestra los avisos de la biblioteca hasta que el usuario los descarte."""
    avisos = st.session_state["avisos_documentos"]
    if not avisos:
        return
    for aviso in avisos:
        st.warning(aviso, icon=":material/warning:")
    st.button("Descartar avisos", icon=":material/close:", on_click=limpiar_avisos, type="tertiary")


def listar_biblioteca(id_usuario):
    """Documentos indexados del usuario en el modo de vectorización actual.

    Args:
        id_usuario: Dueño de la biblioteca.

    Returns:
        list[dict]: Perfiles de los documentos.
    """
    return listar_documentos(obtener_cliente_chroma(id_usuario, proveedor_actual()))
