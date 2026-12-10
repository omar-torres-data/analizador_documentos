"""Envío de correos con los códigos de verificación y recuperación.

Los datos del servidor se leen de variables de entorno (nunca en el código):
    SMTP_USUARIO     Cuenta que envía (por ejemplo, tu Gmail)
    SMTP_CONTRASENA  Contraseña de aplicación de esa cuenta
    SMTP_SERVIDOR    Opcional; por defecto smtp.gmail.com
    SMTP_PUERTO      Opcional; por defecto 465 (SSL)
"""

SERVIDOR_POR_DEFECTO = "smtp.gmail.com"
PUERTO_POR_DEFECTO = 465

# Sin servidor de correo configurado, el código se muestra en pantalla.
# Solo para pruebas en tu equipo: pon False antes de desplegar la aplicación.
MOSTRAR_CODIGO_SIN_CORREO = True

ASUNTO_VERIFICACION = "Tu código para activar la cuenta"
ASUNTO_RECUPERACION = "Tu código para restablecer la contraseña"
PLANTILLA_CORREO = (
    "Hola {usuario}:\n\n"
    "Tu código es: {codigo}\n\n"
    "Vence en {minutos} minutos. Si no lo pediste, ignora este mensaje."
)
