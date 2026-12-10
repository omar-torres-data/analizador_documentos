"""Lleva los Secrets de Streamlit (en la nube) a las variables de entorno."""

import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def cargar_secretos_en_entorno():
    """Copia los Secrets de nivel superior a variables de entorno, si aún no existen.

    En Streamlit Community Cloud las claves se escriben en Settings → Secrets.
    Así el resto de la aplicación las lee siempre de las variables de entorno,
    tanto en la nube como en el equipo local. Una variable ya definida no se reemplaza.
    """
    try:
        elementos = list(st.secrets.items())
    except StreamlitSecretNotFoundError:
        # Sin archivo de Secrets (por ejemplo, en el equipo local): no hay nada que copiar.
        return
    for nombre, valor in elementos:
        if isinstance(valor, str) and not os.environ.get(nombre, "").strip():
            os.environ[nombre] = valor.strip()
