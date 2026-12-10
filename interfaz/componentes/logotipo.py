"""Logotipo de la aplicación."""

import streamlit as st

from configuracion.parametros import LEMA_APLICACION, NOMBRE_APLICACION


def dibujar_logotipo():
    """Dibuja el nombre de la aplicación enmarcado, como el logotipo de una publicación."""
    with st.container(border=True, horizontal_alignment="center", gap="xxsmall"):
        st.subheader(NOMBRE_APLICACION, anchor=False)
        st.caption(LEMA_APLICACION)
