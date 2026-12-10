"""Colección de PDF de la que se obtiene la matriz bibliográfica.

Vive en su propia carpeta, separada de la biblioteca. No se borra sola: solo
cuando el usuario quita documentos o empieza una matriz nueva. Más adelante,
estas funciones podrán apoyarse en la base de datos sin cambiar a quien las usa.
"""

import json
import re
import shutil
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

ARCHIVO_DATOS = "coleccion.json"


def existe_coleccion(carpeta):
    """Indica si el usuario ya creó una colección.

    Args:
        carpeta: Carpeta de la colección.

    Returns:
        bool: True si la colección tiene sus datos guardados.
    """
    return (carpeta / ARCHIVO_DATOS).exists()


def crear_coleccion(carpeta, nombre):
    """Crea una colección vacía con su nombre.

    Args:
        carpeta: Carpeta de la colección.
        nombre: Nombre que le da el usuario.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    datos = {"nombre": nombre.strip(), "creada": datetime.now(UTC).isoformat()}
    (carpeta / ARCHIVO_DATOS).write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def leer_nombre(carpeta):
    """Nombre de la colección.

    Args:
        carpeta: Carpeta de la colección.

    Returns:
        str: Nombre guardado, o cadena vacía si no hay colección.
    """
    if not existe_coleccion(carpeta):
        return ""
    datos = json.loads((carpeta / ARCHIVO_DATOS).read_text(encoding="utf-8"))
    return str(datos.get("nombre", ""))


def renombrar_coleccion(carpeta, nombre):
    """Cambia el nombre de la colección.

    Args:
        carpeta: Carpeta de la colección.
        nombre: Nombre nuevo.
    """
    ruta = carpeta / ARCHIVO_DATOS
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    datos["nombre"] = nombre.strip()
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def nombre_para_archivo(nombre):
    """Convierte el nombre de la colección en un nombre de archivo seguro.

    Args:
        nombre: Nombre de la colección.

    Returns:
        str: Texto sin tildes ni espacios, por ejemplo "revision_sistematica_2026".
    """
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    limpio = re.sub(r"[^A-Za-z0-9]+", "_", sin_tildes).strip("_").lower()
    return limpio or "coleccion"


def guardar_archivo(carpeta, nombre_archivo, contenido):
    """Guarda un PDF en la colección (si ya existe uno con ese nombre, lo reemplaza).

    Args:
        carpeta: Carpeta de la colección.
        nombre_archivo: Nombre original del archivo.
        contenido: Bytes del PDF.

    Returns:
        Path: Ruta del archivo guardado.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / Path(nombre_archivo).name
    ruta.write_bytes(contenido)
    return ruta


def listar_archivos(carpeta):
    """PDF de la colección ordenados por nombre.

    Args:
        carpeta: Carpeta de la colección.

    Returns:
        list[Path]: Archivos PDF.
    """
    if not carpeta.exists():
        return []
    return sorted(carpeta.glob("*.pdf"))


def quitar_archivo(carpeta, nombre_archivo):
    """Quita un documento de la colección.

    Args:
        carpeta: Carpeta de la colección.
        nombre_archivo: Nombre del PDF a quitar.
    """
    (carpeta / Path(nombre_archivo).name).unlink(missing_ok=True)


def guardar_matriz(carpeta, nombre_archivo, contenido):
    """Guarda el Excel de la matriz junto a la colección.

    Args:
        carpeta: Carpeta de la colección.
        nombre_archivo: Nombre del Excel.
        contenido: Bytes del Excel.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / nombre_archivo).write_bytes(contenido)


def leer_matriz(carpeta, nombre_archivo):
    """Lee el Excel guardado de la matriz, si existe.

    Args:
        carpeta: Carpeta de la colección.
        nombre_archivo: Nombre del Excel.

    Returns:
        bytes | None: Contenido del Excel o None.
    """
    ruta = carpeta / nombre_archivo
    if not ruta.exists():
        return None
    return ruta.read_bytes()


def descartar_matriz(carpeta, nombre_archivo):
    """Borra el Excel guardado (queda desactualizado al cambiar la colección).

    Args:
        carpeta: Carpeta de la colección.
        nombre_archivo: Nombre del Excel.
    """
    (carpeta / nombre_archivo).unlink(missing_ok=True)


def vaciar_coleccion(carpeta):
    """Borra la colección completa y su matriz.

    Args:
        carpeta: Carpeta de la colección.
    """
    shutil.rmtree(carpeta, ignore_errors=True)
