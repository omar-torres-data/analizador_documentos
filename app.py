"""Punto de entrada del asistente documental: streamlit run app.py"""

import streamlit as st

from configuracion.entorno import obtener_variables_faltantes
from configuracion.parametros import NOMBRE_APLICACION
from interfaz.acceso.pantalla import dibujar_acceso
from interfaz.barra_lateral.menu import dibujar_barra_lateral
from interfaz.componentes.avisos import mostrar_falta_entorno
from interfaz.componentes.encabezado import mostrar_encabezado
from interfaz.estado import iniciar_estado, sincronizar_conversacion, usuario_actual
from interfaz.pestanas.ficha_tecnica import dibujar_pestana_ficha_tecnica
from interfaz.pestanas.preguntas import calcular_firma, dibujar_pestana_preguntas
from interfaz.pestanas.resumen import dibujar_pestana_resumen
from interfaz.secretos import cargar_secretos_en_entorno


def dibujar_aplicacion(usuario):
    """Dibuja la aplicación de un usuario que inició sesión.

    Args:
        usuario: Usuario que inició sesión.
    """
    contexto = dibujar_barra_lateral(usuario)
    # Si cambió el modelo, el modo o el documento, empieza una conversación nueva.
    sincronizar_conversacion(calcular_firma(contexto))
    mostrar_encabezado(contexto["asistente"], contexto["documento"], contexto["modelo"])

    pestana_preguntas, pestana_resumen, pestana_ficha = st.tabs(
        [":material/forum: Preguntas", ":material/translate: Resumen y traducción", ":material/table_view: Ficha técnica"]
    )
    with pestana_preguntas:
        dibujar_pestana_preguntas(contexto)
    with pestana_resumen:
        dibujar_pestana_resumen(contexto)
    with pestana_ficha:
        dibujar_pestana_ficha_tecnica(contexto)


def main():
    """Valida el entorno y muestra el acceso o la aplicación según haya sesión."""
    st.set_page_config(
        page_title=NOMBRE_APLICACION,
        page_icon=":material/auto_stories:",
        layout="centered",
    )
    cargar_secretos_en_entorno()
    faltantes = obtener_variables_faltantes()
    if faltantes:
        mostrar_falta_entorno(faltantes)
        st.stop()

    iniciar_estado()
    usuario = usuario_actual()
    if usuario is None:
        dibujar_acceso()
    else:
        dibujar_aplicacion(usuario)


if __name__ == "__main__":
    main()
