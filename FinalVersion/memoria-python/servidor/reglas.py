"""Reglas de seguridad: quién puede leer, crear, cambiar o borrar cada dato.

Idea general: solo el equipo de cuidado de un paciente y su aparato vinculado ven sus datos.
- Familiares y médicos pueden editar; los vecinos solo ven.
- El aparato del paciente (cuenta anónima) solo cambia su ubicación y batería, marca pastillas y
  actividades como hechas y crea alertas. No puede desmarcar nada.
- Un familiar puede quitar a alguien del equipo y cualquiera puede salirse, pero el paciente nunca se
  queda sin al menos un familiar.

Cada función recibe `u` (la cuenta que pide: {"uid", "anonima"}), la ruta del documento y `leer`, una
función para consultar otros documentos (por ejemplo, el paciente dueño de una subcolección).
"""

from typing import Callable

ROLES = ("familiar", "medico", "vecino")
CAMPOS_QUE_EDITA_LA_FAMILIA = {
    "nombre", "foto", "telefono", "contactoPrincipal", "numeroEmergencia", "dispositivoUid", "zonaSegura", "domicilio",
}
CAMPOS_QUE_CAMBIA_EL_APARATO = {"ubicacion", "bateria", "fueraDeZona", "avisoBateria"}
SUBCOLECCIONES = {"familiares", "medicamentos", "agenda", "tomas", "hechos", "alertas", "recorrido", "equipo", "bitacora"}

Lector = Callable[[str], dict | None]


# ------------------------------------------------------------ ayudantes

def es_cuenta(u: dict) -> bool:
    """Cuenta con correo (un cuidador), no la anónima del aparato del paciente."""
    return not u["anonima"]


def es_cuidador(u: dict, paciente: dict | None) -> bool:
    return bool(paciente) and u["uid"] in (paciente.get("cuidadores") or [])


def rol(u: dict, paciente: dict | None) -> str | None:
    return (paciente.get("roles") or {}).get(u["uid"]) if es_cuidador(u, paciente) else None


def puede_editar(u: dict, paciente: dict | None) -> bool:
    return rol(u, paciente) in ("familiar", "medico")


def es_dispositivo(u: dict, paciente: dict | None) -> bool:
    return bool(paciente) and paciente.get("dispositivoUid") == u["uid"]


def cambiados(viejo: dict, nuevo: dict) -> set[str]:
    """Los campos que son distintos entre la versión guardada y la nueva."""
    return {k for k in set(viejo) | set(nuevo) if k != "id" and viejo.get(k) != nuevo.get(k)}


def codigo_vigente(vinculo: dict | None, tipo: str, pid: str, ahora_ms: int) -> bool:
    return bool(vinculo) and vinculo.get("tipo") == tipo and vinculo.get("pacienteId") == pid \
        and (vinculo.get("expiraMs") or 0) > ahora_ms


def _vinculo_usado(nuevo: dict, leer: Lector) -> dict | None:
    codigo = str(nuevo.get("codigoUsado") or "")
    return leer(f"vinculos/{codigo}") if codigo.isalnum() else None


# --------------------------------------------- cambios al documento del paciente

def crea_paciente(u: dict, nuevo: dict) -> bool:
    return (es_cuenta(u) and nuevo.get("cuidadores") == [u["uid"]]
            and nuevo.get("roles") == {u["uid"]: "familiar"} and nuevo.get("dispositivoUid") is None)


def edita_datos(u: dict, viejo: dict, nuevo: dict) -> bool:
    # Se puede desvincular el aparato (poner None), pero no poner otro: eso se hace con un código.
    return (puede_editar(u, viejo) and cambiados(viejo, nuevo) <= CAMPOS_QUE_EDITA_LA_FAMILIA
            and nuevo.get("dispositivoUid") in (None, viejo.get("dispositivoUid")))


def actualiza_aparato(u: dict, viejo: dict, nuevo: dict) -> bool:
    return es_dispositivo(u, viejo) and cambiados(viejo, nuevo) <= CAMPOS_QUE_CAMBIA_EL_APARATO


def vincula_aparato(u: dict, pid: str, viejo: dict, nuevo: dict, leer: Lector, ahora_ms: int) -> bool:
    return (cambiados(viejo, nuevo) <= {"dispositivoUid", "codigoUsado"} and nuevo.get("dispositivoUid") == u["uid"]
            and codigo_vigente(_vinculo_usado(nuevo, leer), "dispositivo", pid, ahora_ms))


def se_une(u: dict, pid: str, viejo: dict, nuevo: dict, leer: Lector, ahora_ms: int) -> bool:
    """Un cuidador invitado se agrega a sí mismo, con el rol que dice la invitación."""
    vinculo = _vinculo_usado(nuevo, leer)
    antes, despues = viejo.get("cuidadores") or [], nuevo.get("cuidadores") or []
    roles_antes, roles_despues = viejo.get("roles") or {}, nuevo.get("roles") or {}
    return (es_cuenta(u) and cambiados(viejo, nuevo) <= {"cuidadores", "roles", "codigoUsado"}
            and u["uid"] not in antes and set(despues) == set(antes) | {u["uid"]}
            and {k: v for k, v in roles_despues.items() if k != u["uid"]} == roles_antes
            and codigo_vigente(vinculo, "cuidador", pid, ahora_ms) and roles_despues.get(u["uid"]) == vinculo.get("rol"))


def quita_cuidador(u: dict, viejo: dict, nuevo: dict) -> bool:
    """Un familiar quita a alguien del equipo, o cualquiera se sale. Siempre queda un familiar."""
    if not es_cuidador(u, viejo) or not cambiados(viejo, nuevo) <= {"cuidadores", "roles"}:
        return False
    antes, despues = set(viejo.get("cuidadores") or []), set(nuevo.get("cuidadores") or [])
    quitados = antes - despues
    if len(quitados) != 1 or not despues <= antes:
        return False
    quitado = quitados.pop()
    roles_antes, roles_despues = viejo.get("roles") or {}, nuevo.get("roles") or {}
    if roles_despues != {k: v for k, v in roles_antes.items() if k != quitado}:
        return False
    if quitado != u["uid"] and roles_antes.get(u["uid"]) != "familiar":
        return False
    return any(roles_despues.get(c) == "familiar" for c in despues)


# ------------------------------------------------------------- las reglas

def puede_leer(u: dict, ruta: str, documento: dict, leer: Lector) -> bool:
    partes = ruta.split("/")
    if partes[0] == "cuidadores":
        return es_cuenta(u) and partes[1] == u["uid"]
    if partes[0] == "vinculos":
        return True  # se puede leer conociendo el código, pero no listarlos (ver puede_listar)
    if partes[0] == "pacientes" and len(partes) == 2:
        return es_cuidador(u, documento) or es_dispositivo(u, documento)
    if partes[0] == "pacientes" and len(partes) == 4 and partes[2] in SUBCOLECCIONES:
        paciente = leer(f"pacientes/{partes[1]}")
        if partes[2] in ("alertas", "recorrido", "bitacora"):
            return es_cuidador(u, paciente)
        return es_cuidador(u, paciente) or es_dispositivo(u, paciente)
    return False


def puede_listar(coleccion: str) -> bool:
    return coleccion != "vinculos"


def puede_escribir(u: dict, ruta: str, viejo: dict | None, nuevo: dict, leer: Lector, ahora_ms: int) -> bool:
    """Crear (viejo es None) o cambiar un documento."""
    partes = ruta.split("/")
    if partes[0] == "cuidadores":
        return es_cuenta(u) and partes[1] == u["uid"]
    if partes[0] == "vinculos":
        paciente = leer(f"pacientes/{nuevo.get('pacienteId')}") if str(nuevo.get("pacienteId", "")).isalnum() else None
        tipo_valido = nuevo.get("tipo") == "dispositivo" or (nuevo.get("tipo") == "cuidador" and nuevo.get("rol") in ROLES)
        return viejo is None and es_cuenta(u) and puede_editar(u, paciente) and tipo_valido
    if partes[0] == "pacientes" and len(partes) == 2:
        if viejo is None:
            return crea_paciente(u, nuevo)
        pid = partes[1]
        return (edita_datos(u, viejo, nuevo) or actualiza_aparato(u, viejo, nuevo) or quita_cuidador(u, viejo, nuevo)
                or vincula_aparato(u, pid, viejo, nuevo, leer, ahora_ms) or se_une(u, pid, viejo, nuevo, leer, ahora_ms))
    if partes[0] == "pacientes" and len(partes) == 4 and partes[2] in SUBCOLECCIONES:
        paciente, coleccion = leer(f"pacientes/{partes[1]}"), partes[2]
        if coleccion in ("familiares", "medicamentos", "agenda"):
            return puede_editar(u, paciente)
        if coleccion in ("tomas", "hechos"):
            return es_cuidador(u, paciente) or es_dispositivo(u, paciente)
        if coleccion == "alertas":
            if viejo is None:
                return es_dispositivo(u, paciente)
            return es_cuidador(u, paciente) and cambiados(viejo, nuevo) <= {"atendida", "atendidaPor"}
        if coleccion == "recorrido":
            return viejo is None and es_dispositivo(u, paciente)
        if coleccion == "equipo":
            return es_cuidador(u, paciente) and partes[3] == u["uid"]
        if coleccion == "bitacora":
            return viejo is None and es_cuidador(u, paciente) and nuevo.get("autorUid") == u["uid"]
    return False


def puede_borrar(u: dict, ruta: str, leer: Lector) -> bool:
    partes = ruta.split("/")
    if partes[0] == "cuidadores":
        return es_cuenta(u) and partes[1] == u["uid"]
    if partes[0] == "pacientes" and len(partes) == 4 and partes[2] in SUBCOLECCIONES:
        paciente, coleccion = leer(f"pacientes/{partes[1]}"), partes[2]
        if coleccion in ("familiares", "medicamentos", "agenda"):
            return puede_editar(u, paciente)
        if coleccion in ("tomas", "hechos"):
            # Desmarcar lo hacen familiares y médicos; el paciente no, para evitar dobles dosis.
            return puede_editar(u, paciente)
        if coleccion == "equipo":
            return partes[3] == u["uid"] or rol(u, paciente) == "familiar"
    return False
