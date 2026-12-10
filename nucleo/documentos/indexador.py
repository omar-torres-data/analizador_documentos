"""Indexación de documentos: cada PDF se vectoriza una sola vez."""

import hashlib
import io
from pathlib import Path

from nucleo.documentos.almacen import (
    abrir_base,
    eliminar_coleccion,
    esta_completa,
    nombre_coleccion_documento,
    obtener_coleccion,
)
from nucleo.documentos.clasificador import sugerir_perfil
from nucleo.documentos.fragmentador import crear_ids_fragmentos, fragmentar
from nucleo.documentos.lector_pdf import cargar_pdf, contar_paginas, es_pdf_escaneado

ESTADO_INDEXADO = "indexado"
ESTADO_EXISTENTE = "existente"
ESTADO_ESCANEADO = "escaneado"


def calcular_huella(contenido):
    """Calcula la huella SHA-256 del contenido de un archivo.

    Args:
        contenido: Bytes del archivo.

    Returns:
        str: Hash hexadecimal de 64 caracteres.
    """
    return hashlib.sha256(contenido).hexdigest()


def guardar_pdf(nombre_archivo, contenido, huella, carpeta):
    """Guarda el PDF en la carpeta de documentos sin sobrescribir otro distinto.

    Si ya existe un archivo con el mismo nombre y el mismo contenido, se reutiliza;
    si el contenido es distinto, se agrega al nombre parte de la huella.

    Args:
        nombre_archivo: Nombre original del archivo cargado.
        contenido: Bytes del archivo.
        huella: Hash SHA-256 del contenido.
        carpeta: Carpeta de destino.

    Returns:
        Path: Ruta donde quedó guardado el archivo.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    # Path(...).name descarta cualquier ruta que venga en el nombre.
    nombre_seguro = Path(nombre_archivo).name
    ruta = carpeta / nombre_seguro
    if ruta.exists():
        if calcular_huella(ruta.read_bytes()) == huella:
            return ruta
        ruta = carpeta / f"{ruta.stem}_{huella[:8]}{ruta.suffix}"
    ruta.write_bytes(contenido)
    return ruta


def indexar_documento(
    nombre_archivo, contenido, cliente, embeddings, modelo_clasificador, carpeta, modelo_embeddings
):
    """Guarda, clasifica e indexa un PDF si todavía no está indexado.

    Pasos: calcular la huella; si la colección del documento ya está completa,
    no hacer nada más; si no, leer el PDF, rechazarlo si es escaneado, guardarlo
    en la carpeta de documentos, clasificarlo, fragmentarlo y vectorizarlo.

    Args:
        nombre_archivo: Nombre original del archivo.
        contenido: Bytes del PDF.
        cliente: Cliente persistente de Chroma.
        embeddings: Embeddings del modo de vectorización (local o Voyage AI).
        modelo_clasificador: ChatAnthropic para sugerir el perfil.
        carpeta: Carpeta donde se guardan los PDF.
        modelo_embeddings: Nombre del modelo de embeddings (se guarda en la metadata).

    Returns:
        dict: Claves estado (indexado, existente o escaneado), fuente y coleccion.

    Raises:
        anthropic.APIError: Si falla la clasificación.
        voyageai.error.VoyageError: Si falla la vectorización.
    """
    huella = calcular_huella(contenido)
    nombre_coleccion = nombre_coleccion_documento(huella)
    fuente = Path(nombre_archivo).name

    coleccion = obtener_coleccion(cliente, nombre_coleccion)
    if coleccion is not None and esta_completa(coleccion):
        guardar_pdf(nombre_archivo, contenido, huella, carpeta)
        fuente_guardada = (coleccion.metadata or {}).get("fuente", fuente)
        return {"estado": ESTADO_EXISTENTE, "fuente": fuente_guardada, "coleccion": nombre_coleccion}

    paginas = cargar_pdf(io.BytesIO(contenido), fuente)
    if es_pdf_escaneado(paginas):
        return {"estado": ESTADO_ESCANEADO, "fuente": fuente, "coleccion": None}

    ruta = guardar_pdf(nombre_archivo, contenido, huella, carpeta)
    fuente = ruta.name
    # Si el nombre cambió al guardarlo, la metadata de cada página debe coincidir.
    for pagina in paginas:
        pagina.metadata["fuente"] = fuente

    perfil = sugerir_perfil(paginas, fuente, modelo_clasificador)
    fragmentos = fragmentar(paginas)
    ids = crear_ids_fragmentos(fragmentos, huella)

    # Una indexación anterior interrumpida deja una colección incompleta: se rehace.
    eliminar_coleccion(cliente, nombre_coleccion)
    metadatos = {
        "modelo_embeddings": modelo_embeddings,
        "fuente": fuente,
        "huella": huella,
        "paginas": contar_paginas(io.BytesIO(contenido)),
        "fragmentos": len(fragmentos),
        "especialidad": perfil["especialidad"],
        "temas": perfil["temas"],
        "resumen": perfil["resumen"],
    }
    base = abrir_base(cliente, nombre_coleccion, embeddings, metadatos)
    base.add_documents(fragmentos, ids=ids)
    return {"estado": ESTADO_INDEXADO, "fuente": fuente, "coleccion": nombre_coleccion}
