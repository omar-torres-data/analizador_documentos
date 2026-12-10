"""Cuentas de usuario: registro, inicio de sesión, verificación y contraseñas.

- entidades.py           Datos de una cuenta y el error de las operaciones.
- validaciones.py        Reglas de nombre de usuario, correo y contraseña.
- contrasenas.py         Cifrado y comprobación de contraseñas (scrypt).
- codigos.py             Códigos de un solo uso enviados por correo.
- correo.py              Envío de correos (SMTP o en pantalla para pruebas).
- repositorio.py         Interfaz de acceso a datos (qué se guarda).
- repositorio_sqlite.py  Implementación con SQLite (cómo se guarda).
- registro.py, sesion.py, recuperacion.py, cuenta.py   Casos de uso.
"""
