"""Envío de correos: por SMTP o, solo en pruebas locales, mostrados en pantalla."""

import smtplib
import ssl
from email.message import EmailMessage
from typing import Protocol

from configuracion.correo import PUERTO_POR_DEFECTO, SERVIDOR_POR_DEFECTO
from configuracion.entorno import (
    VARIABLE_SMTP_CONTRASENA,
    VARIABLE_SMTP_PUERTO,
    VARIABLE_SMTP_SERVIDOR,
    VARIABLE_SMTP_USUARIO,
    hay_servidor_correo,
    leer_variable,
)
from nucleo.usuarios.entidades import ErrorCuenta


class EnviadorCorreo(Protocol):
    """Cualquier forma de enviar un correo de texto."""

    def enviar(self, destinatario: str, asunto: str, texto: str) -> None:
        """Envía un correo."""
        ...


class EnviadorSmtp:
    """Envía correos por un servidor SMTP con SSL."""

    def __init__(self, servidor, puerto, usuario, contrasena):
        """Guarda los datos de conexión.

        Args:
            servidor: Dirección del servidor, por ejemplo smtp.gmail.com.
            puerto: Puerto SSL, normalmente 465.
            usuario: Cuenta que envía.
            contrasena: Contraseña de aplicación de esa cuenta.
        """
        self.servidor = servidor
        self.puerto = puerto
        self.usuario = usuario
        self.contrasena = contrasena

    def enviar(self, destinatario, asunto, texto):
        """Envía un correo de texto.

        Args:
            destinatario: Correo de destino.
            asunto: Asunto del mensaje.
            texto: Cuerpo del mensaje.

        Raises:
            ErrorCuenta: Si el servidor rechaza el envío o no responde.
        """
        mensaje = EmailMessage()
        mensaje["From"] = self.usuario
        mensaje["To"] = destinatario
        mensaje["Subject"] = asunto
        mensaje.set_content(texto)
        try:
            contexto = ssl.create_default_context()
            with smtplib.SMTP_SSL(self.servidor, self.puerto, context=contexto, timeout=20) as conexion:
                conexion.login(self.usuario, self.contrasena)
                conexion.send_message(mensaje)
        except (smtplib.SMTPException, OSError) as error:
            raise ErrorCuenta("No se pudo enviar el correo. Intenta de nuevo más tarde.") from error


class EnviadorPantalla:
    """Guarda los correos en memoria para mostrarlos en pantalla (solo pruebas locales)."""

    def __init__(self):
        """Empieza sin mensajes."""
        self.mensajes = []

    def enviar(self, destinatario, asunto, texto):
        """Guarda el correo en lugar de enviarlo.

        Args:
            destinatario: Correo de destino.
            asunto: Asunto del mensaje.
            texto: Cuerpo del mensaje.
        """
        self.mensajes.append({"destinatario": destinatario, "asunto": asunto, "texto": texto})


def crear_enviador(permitir_pantalla):
    """Elige cómo enviar los correos según la configuración.

    Args:
        permitir_pantalla: True si, sin servidor de correo, se pueden mostrar en pantalla.

    Returns:
        EnviadorCorreo: SMTP si está configurado; si no, en pantalla.

    Raises:
        ErrorCuenta: Si no hay servidor de correo y no se permite mostrarlos en pantalla.
    """
    if hay_servidor_correo():
        puerto = leer_variable(VARIABLE_SMTP_PUERTO) or str(PUERTO_POR_DEFECTO)
        return EnviadorSmtp(
            leer_variable(VARIABLE_SMTP_SERVIDOR) or SERVIDOR_POR_DEFECTO,
            int(puerto),
            leer_variable(VARIABLE_SMTP_USUARIO),
            leer_variable(VARIABLE_SMTP_CONTRASENA),
        )
    if permitir_pantalla:
        return EnviadorPantalla()
    raise ErrorCuenta("El envío de correos no está configurado. Avisa al administrador.")
