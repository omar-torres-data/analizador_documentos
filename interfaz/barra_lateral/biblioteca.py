"""Sección Biblioteca: cargar PDF del usuario e indexarlos."""

import anthropic
import streamlit as st
import voyageai.error

from configuracion.modelos import MODELO_CLASIFICADOR, obtener_modelo_embeddings
from configuracion.rutas import obtener_carpeta_documentos
from interfaz.barra_lateral.ajustes import proveedor_actual
from interfaz.estado import CLAVE_DOCUMENTO, limpiar_avisos, notificar, registrar_aviso
from interfaz.recursos import obtener_cliente_chroma, obtener_embeddings, obtener_modelo
from nucleo.documentos.almacen import listar_documentos
from nucleo.documentos.indexador import ESTADO_ESCANEADO, ESTADO_EXISTENTE, indexar_documento


def indexar_archivo(archivo, id_usuario):
    """Indexa un PDF cargado en la biblioteca del usuario.

    Args:
        archivo: UploadedFile de Streamlit.
        id_usuario: Dueño de la biblioteca.

    Returns:
        dict: Resultado de indexar_documento.
    """
    proveedor = proveedor_actual()
    return indexar_documento(
        archivo.name,
        archivo.getvalue(),
        obtener_cliente_chroma(id_usuario, proveedor),
        obtener_embeddings(proveedor),
        obtener_modelo(MODELO_CLASIFICADOR),
        obtener_carpeta_documentos(id_usuario),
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


def procesar_archivo(archivo, id_usuario):
    """Indexa un archivo mostrando su progreso y registra los errores como avisos.

    Args:
        archivo: UploadedFile de Streamlit.
        id_usuario: Dueño de la biblioteca.
    """
    with st.status(f"Procesando {archivo.name}", expanded=False) as estado:
        try:
            resultado = indexar_archivo(archivo, id_usuario)
        except anthropic.APIError as error:
            estado.update(label=f"Error con {archivo.name}", state="error")
            registrar_aviso(f"No se pudo clasificar {archivo.name}: {error.message}")
            return
        except voyageai.error.RateLimitError:
            estado.update(label=f"Límite de Voyage AI con {archivo.name}", state="error")
            registrar_aviso(
                f"No se pudo vectorizar {archivo.name} por el límite de solicitudes de Voyage AI. "
                "Espera un minuto y vuelve a cargarlo."
            )
            return
        except voyageai.error.VoyageError as error:
            estado.update(label=f"Error con {archivo.name}", state="error")
            registrar_aviso(f"No se pudo vectorizar {archivo.name}: {error}")
            return
        informar_resultado(resultado, estado)


def procesar_cargas(archivos, id_usuario):
    """Procesa solo los archivos que no se han procesado en esta sesión.

    Args:
        archivos: Lista de UploadedFile.
        id_usuario: Dueño de la biblioteca.

    Returns:
        bool: True si se procesó al menos un archivo nuevo.
    """
    hubo_nuevos = False
    for archivo in archivos or []:
        if archivo.file_id in st.session_state["archivos_procesados"]:
            continue
        st.session_state["archivos_procesados"].add(archivo.file_id)
        procesar_archivo(archivo, id_usuario)
        hubo_nuevos = True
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
            help="Cada documento se indexa una sola vez y queda guardado en tu biblioteca.",
        )
        if procesar_cargas(archivos, id_usuario):
            st.session_state["version_cargador"] = st.session_state["version_cargador"] + 1
            st.rerun()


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
