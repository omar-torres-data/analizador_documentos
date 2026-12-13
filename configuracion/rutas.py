"""Carpetas y archivos del proyecto.

Los datos de cada usuario viven en datos/usuarios/<id>/:
    documentos/                  Biblioteca: PDF para preguntas y resúmenes (solo el usuario los borra)
    base_vectorial/<modelo>/     Índices de Chroma (uno por modelo de embeddings)
    coleccion_bibliografica/     PDF de la matriz bibliográfica y su Excel
"""

from pathlib import Path

from configuracion.modelos import obtener_modelo_embeddings

CARPETA_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_DATOS = CARPETA_PROYECTO / "datos"
ARCHIVO_BASE_DATOS = CARPETA_DATOS / "usuarios.db"
CARPETA_USUARIOS = CARPETA_DATOS / "usuarios"
CARPETA_MODELOS = CARPETA_PROYECTO / "modelos"
CARPETA_FUENTES = CARPETA_PROYECTO / "recursos" / "fuentes"


def obtener_carpeta_usuario(id_usuario):
    """Carpeta con todos los datos de un usuario.

    Args:
        id_usuario: Identificador numérico del usuario.

    Returns:
        Path: datos/usuarios/<id>.
    """
    return CARPETA_USUARIOS / str(id_usuario)


def obtener_carpeta_documentos(id_usuario):
    """Carpeta donde se guardan los PDF de un usuario.

    Args:
        id_usuario: Identificador numérico del usuario.

    Returns:
        Path: datos/usuarios/<id>/documentos.
    """
    return obtener_carpeta_usuario(id_usuario) / "documentos"


def obtener_carpeta_base_vectorial(id_usuario, proveedor):
    """Carpeta de la base vectorial de un usuario para un modo de vectorización.

    Args:
        id_usuario: Identificador numérico del usuario.
        proveedor: "local" o "voyage".

    Returns:
        Path: datos/usuarios/<id>/base_vectorial/<modelo>.
    """
    nombre_modelo = obtener_modelo_embeddings(proveedor).replace("/", "__")
    return obtener_carpeta_usuario(id_usuario) / "base_vectorial" / nombre_modelo


def obtener_carpeta_coleccion_bibliografica(id_usuario):
    """Carpeta con la colección de la matriz bibliográfica de un usuario.

    Está separada de la biblioteca: borrar la colección no afecta a los documentos
    que se usan para preguntas y resúmenes.

    Args:
        id_usuario: Identificador numérico del usuario.

    Returns:
        Path: datos/usuarios/<id>/coleccion_bibliografica.
    """
    return obtener_carpeta_usuario(id_usuario) / "coleccion_bibliografica"
