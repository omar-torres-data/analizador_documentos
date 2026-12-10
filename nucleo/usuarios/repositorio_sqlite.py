"""Implementación del repositorio de usuarios con SQLite (incluido en Python).

Cada operación abre y cierra su propia conexión: es seguro con los hilos de
Streamlit y no deja conexiones abiertas.
"""

import sqlite3
from contextlib import closing

from nucleo.usuarios.entidades import CodigoGuardado, Cuenta
from nucleo.usuarios.tiempo import a_texto, ahora

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_usuario    TEXT    NOT NULL UNIQUE,
    correo            TEXT    NOT NULL UNIQUE,
    hash_contrasena   TEXT    NOT NULL,
    verificado        INTEGER NOT NULL DEFAULT 0,
    intentos_fallidos INTEGER NOT NULL DEFAULT 0,
    bloqueado_hasta   TEXT,
    creado_en         TEXT    NOT NULL
);
CREATE TABLE IF NOT EXISTS codigos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    proposito   TEXT    NOT NULL,
    hash_codigo TEXT    NOT NULL,
    vence       TEXT    NOT NULL,
    intentos    INTEGER NOT NULL DEFAULT 0,
    usado       INTEGER NOT NULL DEFAULT 0,
    creado_en   TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_codigos_usuario ON codigos (id_usuario, proposito);
"""

COLUMNAS_CUENTA = (
    "id, nombre_usuario, correo, hash_contrasena, verificado, intentos_fallidos, bloqueado_hasta"
)


def fila_a_cuenta(fila):
    """Convierte una fila de la tabla usuarios en Cuenta.

    Args:
        fila: sqlite3.Row o None.

    Returns:
        Cuenta | None: La cuenta, o None si no hay fila.
    """
    if fila is None:
        return None
    return Cuenta(
        id=fila["id"],
        nombre_usuario=fila["nombre_usuario"],
        correo=fila["correo"],
        hash_contrasena=fila["hash_contrasena"],
        verificado=bool(fila["verificado"]),
        intentos_fallidos=fila["intentos_fallidos"],
        bloqueado_hasta=fila["bloqueado_hasta"],
    )


class RepositorioSqlite:
    """Guarda cuentas y códigos en un archivo SQLite."""

    def __init__(self, ruta_archivo):
        """Prepara el archivo de la base y crea las tablas si no existen.

        Args:
            ruta_archivo: Path del archivo .db.
        """
        self.ruta_archivo = ruta_archivo
        self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.conectar()) as conexion:
            conexion.executescript(ESQUEMA)

    def conectar(self):
        """Abre una conexión con filas accesibles por nombre de columna.

        Returns:
            sqlite3.Connection: Conexión nueva.
        """
        conexion = sqlite3.connect(self.ruta_archivo)
        conexion.row_factory = sqlite3.Row
        conexion.execute("PRAGMA foreign_keys = ON")
        return conexion

    def consultar_uno(self, sql, parametros):
        """Ejecuta una consulta y devuelve la primera fila.

        Args:
            sql: Consulta con marcadores ?.
            parametros: Valores de los marcadores.

        Returns:
            sqlite3.Row | None: Primera fila o None.
        """
        with closing(self.conectar()) as conexion:
            return conexion.execute(sql, parametros).fetchone()

    def ejecutar(self, sql, parametros):
        """Ejecuta una instrucción que modifica datos y la confirma.

        Args:
            sql: Instrucción con marcadores ?.
            parametros: Valores de los marcadores.

        Returns:
            int | None: Id de la última fila insertada.
        """
        with closing(self.conectar()) as conexion, conexion:
            return conexion.execute(sql, parametros).lastrowid

    def crear_cuenta(self, nombre_usuario, correo, hash_contrasena, verificado):
        """Guarda una cuenta nueva y la devuelve con su id."""
        id_usuario = self.ejecutar(
            "INSERT INTO usuarios (nombre_usuario, correo, hash_contrasena, verificado, creado_en) "
            "VALUES (?, ?, ?, ?, ?)",
            (nombre_usuario, correo, hash_contrasena, int(verificado), a_texto(ahora())),
        )
        return Cuenta(id_usuario or 0, nombre_usuario, correo, hash_contrasena, verificado, 0, None)

    def buscar_por_id(self, id_usuario):
        """Busca una cuenta por su id."""
        fila = self.consultar_uno(f"SELECT {COLUMNAS_CUENTA} FROM usuarios WHERE id = ?", (id_usuario,))
        return fila_a_cuenta(fila)

    def buscar_por_nombre_o_correo(self, identificador):
        """Busca una cuenta por nombre de usuario o por correo."""
        fila = self.consultar_uno(
            f"SELECT {COLUMNAS_CUENTA} FROM usuarios WHERE nombre_usuario = ? OR correo = ?",
            (identificador, identificador),
        )
        return fila_a_cuenta(fila)

    def existe_nombre(self, nombre_usuario):
        """Indica si el nombre de usuario ya está en uso."""
        return self.consultar_uno("SELECT 1 FROM usuarios WHERE nombre_usuario = ?", (nombre_usuario,)) is not None

    def existe_correo(self, correo):
        """Indica si el correo ya está registrado."""
        return self.consultar_uno("SELECT 1 FROM usuarios WHERE correo = ?", (correo,)) is not None

    def marcar_verificado(self, id_usuario):
        """Marca el correo de la cuenta como confirmado."""
        self.ejecutar("UPDATE usuarios SET verificado = 1 WHERE id = ?", (id_usuario,))

    def cambiar_contrasena(self, id_usuario, hash_contrasena):
        """Reemplaza el hash de la contraseña."""
        self.ejecutar("UPDATE usuarios SET hash_contrasena = ? WHERE id = ?", (hash_contrasena, id_usuario))

    def registrar_fallo(self, id_usuario, intentos, bloqueado_hasta):
        """Guarda los intentos fallidos de inicio de sesión y el bloqueo."""
        self.ejecutar(
            "UPDATE usuarios SET intentos_fallidos = ?, bloqueado_hasta = ? WHERE id = ?",
            (intentos, bloqueado_hasta, id_usuario),
        )

    def reiniciar_fallos(self, id_usuario):
        """Pone en cero los intentos fallidos y quita el bloqueo."""
        self.registrar_fallo(id_usuario, 0, None)

    def guardar_codigo(self, id_usuario, proposito, hash_codigo, vence):
        """Guarda un código nuevo e invalida los anteriores del mismo propósito."""
        with closing(self.conectar()) as conexion, conexion:
            conexion.execute(
                "UPDATE codigos SET usado = 1 WHERE id_usuario = ? AND proposito = ?",
                (id_usuario, proposito),
            )
            conexion.execute(
                "INSERT INTO codigos (id_usuario, proposito, hash_codigo, vence, creado_en) "
                "VALUES (?, ?, ?, ?, ?)",
                (id_usuario, proposito, hash_codigo, vence, a_texto(ahora())),
            )

    def obtener_codigo(self, id_usuario, proposito):
        """Devuelve el último código sin usar de ese propósito."""
        fila = self.consultar_uno(
            "SELECT id, hash_codigo, vence, intentos FROM codigos "
            "WHERE id_usuario = ? AND proposito = ? AND usado = 0 ORDER BY id DESC LIMIT 1",
            (id_usuario, proposito),
        )
        if fila is None:
            return None
        return CodigoGuardado(fila["id"], fila["hash_codigo"], fila["vence"], fila["intentos"])

    def sumar_intento_codigo(self, id_codigo):
        """Suma un intento fallido al código."""
        self.ejecutar("UPDATE codigos SET intentos = intentos + 1 WHERE id = ?", (id_codigo,))

    def marcar_codigo_usado(self, id_codigo):
        """Invalida el código para que no se pueda volver a usar."""
        self.ejecutar("UPDATE codigos SET usado = 1 WHERE id = ?", (id_codigo,))
