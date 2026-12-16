"""Pestaña Preguntas: chat sobre el documento elegido, con citas y descarga en PDF."""

import uuid

import anthropic
import streamlit as st
import voyageai.error

from configuracion.parametros import LONGITUD_MAXIMA_MENSAJE, MODO_DIAGNOSTICO
from interfaz.componentes.avisos import mostrar_advertencia, mostrar_estado_vacio, mostrar_fuentes
from interfaz.estado import agregar_mensaje
from interfaz.formato import nombre_corto_modelo
from interfaz.recursos import obtener_checkpointer, obtener_modelo, obtener_recuperador
from nucleo.exportacion.pdf_respuesta import generar_pdf_respuesta
from nucleo.preguntas.conversacion import enviar_mensaje
from nucleo.preguntas.fabrica import crear_agente

AVATAR_USUARIO = ":material/person:"
MENSAJE_LIMITE_VOYAGE = (
    "Se alcanzó el límite de solicitudes de Voyage AI. Espera un minuto y vuelve a preguntar. "
    "Si tu cuenta de Voyage no tiene un método de pago registrado, el límite es de 3 solicitudes "
    "por minuto; al agregarlo, el límite aumenta (los tokens gratuitos se mantienen)."
)


def calcular_firma(contexto):
    """Identifica la configuración de la conversación (modelo, modo y documento).

    Args:
        contexto: Configuración devuelta por la barra lateral.

    Returns:
        tuple: Firma inmutable; si cambia, la conversación debe empezar de nuevo.
    """
    colecciones = []
    for documento in contexto["documentos"]:
        colecciones.append(documento["coleccion"])
    colecciones.sort()
    return (
        contexto["id_usuario"],
        contexto["modelo"],
        contexto["proveedor"],
        contexto["asistente"]["instrucciones"],
        tuple(colecciones),
    )


def obtener_agente(contexto):
    """Devuelve el agente de la configuración actual, creándolo solo si cambió.

    Args:
        contexto: Configuración devuelta por la barra lateral.

    Returns:
        CompiledStateGraph: Agente listo para conversar.
    """
    firma = calcular_firma(contexto)
    if st.session_state["agente"] is not None and st.session_state["firma_agente"] == firma:
        return st.session_state["agente"]

    # La app trabaja con un documento a la vez.
    documento = contexto["documentos"][0]
    recuperador = obtener_recuperador(contexto["id_usuario"], contexto["proveedor"], documento["coleccion"])
    agente = crear_agente(
        obtener_modelo(contexto["modelo"]),
        recuperador,
        contexto["asistente"],
        contexto["documentos"],
        obtener_checkpointer(),
    )
    st.session_state["agente"] = agente
    st.session_state["firma_agente"] = firma
    return agente


def mostrar_boton_pdf(mensaje):
    """Muestra el botón para descargar la respuesta en PDF.

    Args:
        mensaje: Mensaje del asistente con las claves id y pdf.
    """
    if not mensaje.get("pdf"):
        return
    st.download_button(
        "Descargar PDF",
        data=mensaje["pdf"],
        file_name=f"respuesta_{mensaje['id'][:8]}.pdf",
        mime="application/pdf",
        key=f"pdf_{mensaje['id']}",
        icon=":material/picture_as_pdf:",
        on_click="ignore",
        type="tertiary",
    )


def formatear_nota(nota):
    """Nota del reranker con dos decimales, o un guion si no hay reranker.

    Args:
        nota: Nota de 0 a 1, o None.

    Returns:
        str: Por ejemplo "0.87" o "—".
    """
    return "—" if nota is None else f"{nota:.2f}"


def mostrar_diagnostico(fragmentos):
    """En modo diagnóstico, muestra la página y la nota de cada fragmento, aparte de la respuesta.

    Args:
        fragmentos: Lista de {fuente, pagina, nota} en el orden de la búsqueda, o None
            si el agente no buscó.
    """
    if not MODO_DIAGNOSTICO or fragmentos is None:
        return
    with st.expander("Diagnóstico de la búsqueda", icon=":material/troubleshoot:"):
        if not fragmentos:
            st.caption("Ningún fragmento superó los filtros de relevancia.")
            return
        for posicion, fragmento in enumerate(fragmentos, start=1):
            st.caption(
                f"{posicion}. {fragmento['fuente']} · página {fragmento['pagina']} · "
                f"nota {formatear_nota(fragmento.get('nota'))}"
            )


def mostrar_mensaje_asistente(mensaje):
    """Dibuja el contenido de un mensaje del asistente.

    Args:
        mensaje: Diccionario del historial con rol "assistant".
    """
    if mensaje.get("error"):
        st.error(mensaje["contenido"], icon=":material/error:")
        return
    st.markdown(mensaje["contenido"])
    mostrar_fuentes(mensaje.get("fuentes", []))
    mostrar_diagnostico(mensaje.get("diagnostico"))
    mostrar_boton_pdf(mensaje)


def mostrar_historial(asistente):
    """Dibuja todos los mensajes de la conversación actual.

    Args:
        asistente: Definición del Asistente virtual (su icono se usa como avatar).
    """
    for mensaje in st.session_state["historial"]:
        if mensaje["rol"] == "user":
            with st.chat_message("user", avatar=AVATAR_USUARIO):
                st.markdown(mensaje["contenido"])
        else:
            with st.chat_message("assistant", avatar=asistente["icono"]):
                mostrar_mensaje_asistente(mensaje)


def responder(pregunta, contexto):
    """Envía la pregunta al agente, muestra la respuesta y la guarda en el historial.

    Args:
        pregunta: Texto del usuario.
        contexto: Configuración devuelta por la barra lateral.
    """
    asistente = contexto["asistente"]
    agregar_mensaje({"id": str(uuid.uuid4()), "rol": "user", "contenido": pregunta})
    with st.chat_message("user", avatar=AVATAR_USUARIO):
        st.markdown(pregunta)

    with st.chat_message("assistant", avatar=asistente["icono"]):
        mensaje = {"id": str(uuid.uuid4()), "rol": "assistant"}
        try:
            with st.spinner("Analizando la pregunta…"):
                agente = obtener_agente(contexto)
                resultado = enviar_mensaje(agente, pregunta, st.session_state["id_conversacion"])
        except anthropic.APIError as error:
            mensaje["error"] = True
            mensaje["contenido"] = (
                f"No se pudo obtener la respuesta del modelo: {error.message} "
                "Intenta de nuevo en unos segundos o elige otro modelo en Ajustes."
            )
            agregar_mensaje(mensaje)
            mostrar_mensaje_asistente(mensaje)
            return
        except voyageai.error.RateLimitError:
            mensaje["error"] = True
            mensaje["contenido"] = MENSAJE_LIMITE_VOYAGE
            agregar_mensaje(mensaje)
            mostrar_mensaje_asistente(mensaje)
            return
        except voyageai.error.VoyageError as error:
            mensaje["error"] = True
            mensaje["contenido"] = f"No se pudo buscar en los documentos (Voyage AI): {error}"
            agregar_mensaje(mensaje)
            mostrar_mensaje_asistente(mensaje)
            return

        mensaje["contenido"] = resultado["respuesta"]
        mensaje["fuentes"] = resultado["fuentes"]
        # Sin búsqueda (por ejemplo, un saludo) no hay nada que diagnosticar.
        mensaje["diagnostico"] = resultado["diagnostico"] if resultado["busco"] else None
        mensaje["pdf"] = generar_pdf_respuesta(
            pregunta,
            resultado["respuesta"],
            resultado["fuentes"],
            f"{asistente['nombre']} · {asistente['especialidad']}",
            nombre_corto_modelo(contexto["modelo"]),
            asistente["advertencia"],
        )
        agregar_mensaje(mensaje)
        mostrar_mensaje_asistente(mensaje)


def dibujar_pestana_preguntas(contexto):
    """Dibuja la pestaña: advertencia, historial y entrada del chat.

    Args:
        contexto: Configuración devuelta por el menú lateral.
    """
    hay_documentos = bool(contexto["documentos"])
    mostrar_advertencia(contexto["asistente"])
    if not hay_documentos:
        mostrar_estado_vacio()
    mostrar_historial(contexto["asistente"])

    marcador = "Escribe tu pregunta sobre el documento…"
    if not hay_documentos:
        marcador = "Elige un documento para empezar"
    pregunta = st.chat_input(
        marcador,
        max_chars=LONGITUD_MAXIMA_MENSAJE,
        disabled=not hay_documentos,
        submit_mode="disable",
    )
    if not pregunta:
        return

    texto = pregunta.strip()
    if not texto:
        return
    # max_chars limita la entrada en el navegador; se valida también aquí.
    if len(texto) > LONGITUD_MAXIMA_MENSAJE:
        st.warning(f"El mensaje supera los {LONGITUD_MAXIMA_MENSAJE} caracteres permitidos.")
        return
    responder(texto, contexto)
