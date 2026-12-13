"""Mantenimiento de la biblioteca: reemplazar y eliminar documentos.

Estas acciones solo ocurren cuando el usuario las pide; la biblioteca
nunca se borra de forma automática.
"""

from pathlib import Path

from nucleo.documentos.almacen import eliminar_coleccion, nombre_coleccion_documento
from nucleo.documentos.indexador import calcular_huella


def trasladar_carpeta_antigua(carpeta_antigua, carpeta_nueva):
    """Mueve la biblioteca de su carpeta anterior a la nueva, sin borrar nada.

    Solo actúa si la carpeta antigua existe y la nueva todavía no.

    Args:
        carpeta_antigua: Carpeta usada por versiones anteriores.
        carpeta_nueva: Carpeta actual.
    """
    if carpeta_antigua.exists() and not carpeta_nueva.exists():
        carpeta_antigua.rename(carpeta_nueva)


def buscar_version_anterior(nombre_archivo, contenido, carpeta):
    """Busca en la biblioteca un PDF con el mismo nombre y contenido distinto.

    Args:
        nombre_archivo: Nombre del PDF que se está cargando.
        contenido: Bytes del PDF que se está cargando.
        carpeta: Carpeta de documentos del usuario.

    Returns:
        dict | None: Claves fuente y coleccion de la versión anterior;
            None si no hay otro PDF con ese nombre o si es idéntico.
    """
    ruta = carpeta / Path(nombre_archivo).name
    if not ruta.exists():
        return None
    huella_anterior = calcular_huella(ruta.read_bytes())
    if huella_anterior == calcular_huella(contenido):
        return None
    return {"fuente": ruta.name, "coleccion": nombre_coleccion_documento(huella_anterior)}


def borrar_pdf(carpeta, fuente, nombre_coleccion):
    """Borra el PDF de un documento solo si su contenido corresponde a la colección.

    La comprobación evita borrar otro archivo que haya quedado con el mismo nombre.

    Args:
        carpeta: Carpeta de documentos del usuario.
        fuente: Nombre del archivo PDF.
        nombre_coleccion: Colección del documento que se elimina.
    """
    ruta = carpeta / Path(fuente).name
    if not ruta.exists():
        return
    if nombre_coleccion_documento(calcular_huella(ruta.read_bytes())) == nombre_coleccion:
        ruta.unlink()


def eliminar_documento(clientes, carpeta, fuente, nombre_coleccion):
    """Elimina un documento de la biblioteca: su PDF y sus bases vectoriales.

    El nombre de la colección sale de la huella del contenido, así que es el
    mismo en todos los modos de vectorización.

    Args:
        clientes: Clientes de Chroma de todos los modos de vectorización.
        carpeta: Carpeta de documentos del usuario.
        fuente: Nombre del archivo PDF.
        nombre_coleccion: Colección del documento.
    """
    for cliente in clientes:
        eliminar_coleccion(cliente, nombre_coleccion)
    borrar_pdf(carpeta, fuente, nombre_coleccion)
