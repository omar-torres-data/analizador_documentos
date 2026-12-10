"""El Asistente virtual y las especialidades a las que se adapta.

La aplicación tiene un solo rol, el Asistente virtual. Su enfoque depende de los
manuales elegidos: al indexar cada documento, el clasificador detecta su
especialidad y el asistente usa las instrucciones y la advertencia de esa
especialidad. El usuario no elige ni crea roles.
"""

NOMBRE_ASISTENTE = "Asistente virtual"
ICONO_ASISTENTE = ":material/support_agent:"
INSTRUCCIONES_BASE = (
    "Eres un asistente virtual que ayuda a consultar y comprender los manuales que el "
    "usuario eligió. Responde con claridad, de forma ordenada y con un tono profesional "
    "y cercano."
)

ADVERTENCIA_SALUD = (
    "La aplicación responde según los documentos cargados y no reemplaza la "
    "valoración de un profesional de la salud. Ante una urgencia, acude a un servicio médico."
)
ADVERTENCIA_DERECHO = (
    "La aplicación responde según los documentos cargados y no reemplaza la "
    "asesoría de un abogado. Verifica la vigencia de las normas antes de actuar."
)

CLAVE_GENERAL = "general"

# Claves compatibles con los documentos ya indexados (metadato rol_sugerido).
ESPECIALIDADES = {
    "auxiliar_medicina": {
        "nombre": "Medicina",
        "icono": ":material/medical_services:",
        "dominio": "medicina, salud, enfermería, farmacología, protocolos clínicos, anatomía",
        "enfoque": (
            "Los manuales son de salud. Explica con lenguaje claro y preciso, define los "
            "términos técnicos la primera vez que aparezcan y ordena en pasos los procedimientos. "
            "Nunca des un diagnóstico ni indiques dosis para un paciente concreto: remite al profesional."
        ),
        "advertencia": ADVERTENCIA_SALUD,
    },
    "derecho_civil": {
        "nombre": "Derecho civil",
        "icono": ":material/gavel:",
        "dominio": "derecho civil, contratos, obligaciones, familia, sucesiones, bienes, leyes, códigos",
        "enfoque": (
            "Los manuales son jurídicos. Responde con rigor y tono formal, identifica el artículo "
            "o la sección que sustenta cada afirmación y distingue entre lo que dice la norma y su "
            "posible interpretación. Señala cuando un caso requiere un abogado."
        ),
        "advertencia": ADVERTENCIA_DERECHO,
    },
    "algoritmos": {
        "nombre": "Algoritmos",
        "icono": ":material/account_tree:",
        "dominio": "algoritmos, programación, estructuras de datos, complejidad computacional, grafos, ordenamiento",
        "enfoque": (
            "Los manuales son de algoritmos y programación. Explica la idea intuitiva antes que los "
            "detalles, indica la complejidad temporal y espacial cuando sea pertinente y, si ayuda, "
            "incluye pseudocódigo o código breve en bloques de código."
        ),
        "advertencia": None,
    },
    "matematico": {
        "nombre": "Matemáticas",
        "icono": ":material/functions:",
        "dominio": "matemáticas, álgebra, cálculo, geometría, estadística, probabilidad, teoremas",
        "enfoque": (
            "Los manuales son de matemáticas. Presenta las definiciones con precisión, desarrolla "
            "los razonamientos paso a paso y escribe las expresiones en notación LaTeX entre signos $ "
            "cuando sea útil."
        ),
        "advertencia": None,
    },
    "poeta": {
        "nombre": "Literatura",
        "icono": ":material/history_edu:",
        "dominio": "poesía, literatura, narrativa, figuras retóricas, métrica, autores, obras literarias",
        "enfoque": (
            "Los manuales son literarios. Responde con sensibilidad y riqueza expresiva, identifica "
            "recursos literarios, métrica y temas, y cita versos o pasajes textuales cuando apoyen "
            "el análisis."
        ),
        "advertencia": None,
    },
    CLAVE_GENERAL: {
        "nombre": "General",
        "icono": ":material/menu_book:",
        "dominio": "cualquier otro tema que no encaje en las demás especialidades",
        "enfoque": "",
        "advertencia": None,
    },
}


def obtener_especialidad(clave):
    """Devuelve una especialidad por su clave.

    Args:
        clave: Clave de la especialidad (la que guardó el clasificador).

    Returns:
        dict: Definición de la especialidad; la general si la clave no existe.
    """
    if clave in ESPECIALIDADES:
        return ESPECIALIDADES[clave]
    return ESPECIALIDADES[CLAVE_GENERAL]


def normalizar_clave(clave):
    """Convierte una clave desconocida o vacía en la especialidad general.

    Args:
        clave: Clave guardada en los metadatos del documento.

    Returns:
        str: Clave válida de ESPECIALIDADES.
    """
    if clave in ESPECIALIDADES:
        return clave
    return CLAVE_GENERAL


def describir_especialidades():
    """Arma la lista de especialidades para el prompt del clasificador.

    Returns:
        str: Una línea por especialidad con el formato "- clave: dominio".
    """
    lineas = []
    for clave, especialidad in ESPECIALIDADES.items():
        lineas.append(f"- {clave}: {especialidad['dominio']}")
    return "\n".join(lineas)


def construir_asistente(documentos):
    """Adapta el Asistente virtual a la especialidad de los manuales elegidos.

    Si todos los manuales son de la misma especialidad, el asistente usa su
    enfoque. Si son de especialidades distintas, usa el enfoque general y
    menciona cada una. Las advertencias de todas las especialidades presentes
    se muestran siempre.

    Args:
        documentos: Perfiles de los documentos elegidos (con la clave especialidad).

    Returns:
        dict: Claves nombre, icono, clave_especialidad, especialidad (nombre
            visible), icono_especialidad, instrucciones y advertencia (texto o None).
    """
    claves = []
    for documento in documentos:
        clave = normalizar_clave(documento.get("especialidad"))
        if clave not in claves:
            claves.append(clave)

    if len(claves) == 1:
        clave_activa = claves[0]
        especialidad = ESPECIALIDADES[clave_activa]
        nombre_especialidad = especialidad["nombre"]
        enfoque = especialidad["enfoque"]
    elif len(claves) > 1:
        clave_activa = CLAVE_GENERAL
        nombres: list[str] = []
        for clave in claves:
            nombres.append(str(ESPECIALIDADES[clave]["nombre"]))
        nombre_especialidad = "Varias: " + ", ".join(nombres)
        enfoque = (
            "Los manuales elegidos son de distintas especialidades ("
            + ", ".join(nombres)
            + "). Adapta el enfoque a la especialidad del manual del que salga cada respuesta."
        )
    else:
        clave_activa = CLAVE_GENERAL
        nombre_especialidad = ESPECIALIDADES[CLAVE_GENERAL]["nombre"]
        enfoque = ""

    advertencias = []
    for clave in claves:
        advertencia = ESPECIALIDADES[clave]["advertencia"]
        if advertencia and advertencia not in advertencias:
            advertencias.append(advertencia)

    instrucciones = INSTRUCCIONES_BASE
    if enfoque:
        instrucciones = instrucciones + "\n" + enfoque

    return {
        "nombre": NOMBRE_ASISTENTE,
        "icono": ICONO_ASISTENTE,
        "clave_especialidad": clave_activa,
        "especialidad": nombre_especialidad,
        "icono_especialidad": ESPECIALIDADES[clave_activa]["icono"],
        "instrucciones": instrucciones,
        "advertencia": "\n\n".join(advertencias) or None,
    }
