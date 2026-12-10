"""Variables de entorno: claves de acceso y servidor de correo."""

import os

# Obligatorias para arrancar la aplicación.
VARIABLES_ENTORNO = {
    "ANTHROPIC_API_KEY": "clave de Anthropic (modelo de lenguaje)",
}
# Solo se necesita para el modo de vectorización "voyage".
VARIABLE_VOYAGE = ("VOYAGE_API_KEY", "clave de Voyage AI (embeddings)")
# Cuenta que envía los correos con códigos.
VARIABLE_SMTP_USUARIO = "SMTP_USUARIO"
VARIABLE_SMTP_CONTRASENA = "SMTP_CONTRASENA"
VARIABLE_SMTP_SERVIDOR = "SMTP_SERVIDOR"
VARIABLE_SMTP_PUERTO = "SMTP_PUERTO"


def leer_variable(nombre):
    """Lee una variable de entorno sin espacios sobrantes.

    Args:
        nombre: Nombre de la variable.

    Returns:
        str: Su valor, o cadena vacía si no existe.
    """
    return os.environ.get(nombre, "").strip()


def obtener_variables_faltantes():
    """Revisa qué variables de entorno obligatorias no están definidas.

    Returns:
        list[tuple[str, str]]: Pares (nombre, descripción) de las que faltan.
    """
    faltantes = []
    for nombre, descripcion in VARIABLES_ENTORNO.items():
        if not leer_variable(nombre):
            faltantes.append((nombre, descripcion))
    return faltantes


def hay_clave_voyage():
    """Indica si está definida la clave de Voyage AI.

    Returns:
        bool: True si VOYAGE_API_KEY tiene valor.
    """
    return bool(leer_variable(VARIABLE_VOYAGE[0]))


def hay_servidor_correo():
    """Indica si están definidas la cuenta y la contraseña del servidor de correo.

    Returns:
        bool: True si SMTP_USUARIO y SMTP_CONTRASENA tienen valor.
    """
    return bool(leer_variable(VARIABLE_SMTP_USUARIO) and leer_variable(VARIABLE_SMTP_CONTRASENA))
