"""Envío de mensajes al agente y extracción de la respuesta y sus fuentes."""

from langchain_core.messages import HumanMessage, ToolMessage


def obtener_mensajes_del_turno(mensajes):
    """Devuelve los mensajes posteriores a la última pregunta del usuario.

    Con memoria activa, el agente devuelve todo el historial; solo interesan
    los mensajes generados en el turno actual.

    Args:
        mensajes: Lista completa de mensajes del estado del agente.

    Returns:
        list: Mensajes del turno actual (sin la pregunta).
    """
    inicio = 0
    posicion = 0
    for mensaje in mensajes:
        if isinstance(mensaje, HumanMessage):
            inicio = posicion + 1
        posicion = posicion + 1
    return mensajes[inicio:]


def obtener_clave_fuente(fuente):
    """Clave de orden de una fuente: archivo y página.

    Args:
        fuente: Diccionario con fuente y pagina.

    Returns:
        tuple[str, int]: Nombre del archivo y número de página.
    """
    return (fuente["fuente"], fuente["pagina"])


def extraer_fuentes(mensajes_turno):
    """Reúne las páginas consultadas por la herramienta en el turno.

    Args:
        mensajes_turno: Mensajes del turno actual.

    Returns:
        tuple[list[dict], bool]: Fuentes únicas ordenadas por archivo y página, y
            si el agente usó la herramienta de búsqueda.
    """
    fuentes = []
    vistas = set()
    busco = False
    for mensaje in mensajes_turno:
        if not isinstance(mensaje, ToolMessage):
            continue
        busco = True
        for fuente in mensaje.artifact or []:
            clave = obtener_clave_fuente(fuente)
            if clave not in vistas:
                vistas.add(clave)
                fuentes.append(fuente)
    fuentes.sort(key=obtener_clave_fuente)
    return fuentes, busco


def extraer_diagnostico(mensajes_turno):
    """Reúne, en el orden de la búsqueda, cada fragmento entregado al modelo con su nota.

    Args:
        mensajes_turno: Mensajes del turno actual.

    Returns:
        list[dict]: Un diccionario por fragmento con fuente, pagina y nota.
    """
    fragmentos = []
    for mensaje in mensajes_turno:
        if isinstance(mensaje, ToolMessage):
            fragmentos.extend(mensaje.artifact or [])
    return fragmentos


def enviar_mensaje(agente, texto, id_conversacion):
    """Envía un mensaje al agente dentro de una conversación.

    Args:
        agente: Agente creado con crear_agente.
        texto: Mensaje del usuario.
        id_conversacion: thread_id de la conversación actual.

    Returns:
        dict: Claves respuesta (texto), fuentes (lista de {fuente, pagina}),
            busco (bool) y diagnostico (fragmentos en orden, con su nota).

    Raises:
        anthropic.APIError: Si falla la llamada al modelo.
    """
    configuracion = {"configurable": {"thread_id": id_conversacion}}
    resultado = agente.invoke({"messages": [HumanMessage(texto)]}, configuracion)
    mensajes_turno = obtener_mensajes_del_turno(resultado["messages"])
    fuentes, busco = extraer_fuentes(mensajes_turno)
    respuesta = resultado["messages"][-1].text
    return {
        "respuesta": respuesta,
        "fuentes": fuentes,
        "busco": busco,
        "diagnostico": extraer_diagnostico(mensajes_turno),
    }
