"""Forma de cada dato que maneja Memoria.

Los datos viajan como diccionarios (dict) normales. Estas clases solo describen qué campos
tiene cada uno, para que el editor te ayude a completar los nombres. Todos los documentos
leídos de la base de datos traen además su "id".

Fechas: los momentos se guardan en milisegundos desde 1970 (como Date.now() de JavaScript),
los días como texto "AAAA-MM-DD" y las horas como texto "HH:MM".
"""

from typing import Literal, Optional, TypedDict

Rol = Literal["familiar", "medico", "vecino"]

ROLES: list[tuple[Rol, str, str]] = [
    ("familiar", "Familiar", "Ve la ubicación, recibe emergencias y puede editar todo."),
    ("medico", "Médico", "Igual que un familiar: puede ajustar medicinas y horarios."),
    ("vecino", "Vecino o amigo", "Ve la ubicación y recibe emergencias, pero no cambia nada."),
]


def nombre_rol(rol: str) -> str:
    return next((nombre for valor, nombre, _ in ROLES if valor == rol), rol)


class Ubicacion(TypedDict, total=False):
    lat: float
    lng: float
    precision: Optional[float]
    ts: int


class Contacto(TypedDict):
    nombre: str
    telefono: str


class ZonaSegura(TypedDict):
    lat: float  # el centro es la casa de la persona
    lng: float
    radio: int  # metros
    activa: bool


class Domicilio(TypedDict, total=False):
    direccion: str
    foto: Optional[str]  # foto de la fachada, para la pantalla "¿Dónde estoy?"


class Paciente(TypedDict, total=False):
    id: str
    nombre: str
    foto: Optional[str]  # imagen JPEG como "data:image/jpeg;base64,..."
    telefono: str
    contactoPrincipal: Optional[Contacto]
    numeroEmergencia: str
    cuidadores: list[str]  # uid de cada cuenta que lo cuida
    roles: dict[str, Rol]  # uid -> rol
    dispositivoUid: Optional[str]  # cuenta del celular vinculado
    ubicacion: Optional[Ubicacion]
    bateria: Optional[float]  # de 0 a 1
    zonaSegura: Optional[ZonaSegura]
    domicilio: Optional[Domicilio]
    fueraDeZona: bool  # para avisar solo cuando sale, no cada vez que manda su ubicación
    avisoBateria: Optional[str]  # None, "baja" o "critica": el último aviso de batería que se mandó
    consentimiento: dict  # quién aceptó el aviso de privacidad por la persona, y cuándo
    creado: int


class Familiar(TypedDict, total=False):
    id: str
    nombre: str
    parentesco: str
    edad: Optional[int]
    telefono: str
    notas: str
    foto: Optional[str]


class Medicamento(TypedDict, total=False):
    id: str
    nombre: str
    dosis: str
    horarios: list[str]  # ["08:00", "20:00"]
    indicaciones: str
    foto: Optional[str]
    activo: bool


class Toma(TypedDict, total=False):
    id: str
    medicamentoId: str
    fecha: str
    hora: str
    tomadaEn: int
    marcadaPor: str  # "paciente" o el nombre del cuidador que la marcó


class Hecho(TypedDict, total=False):
    """Una actividad de la agenda marcada como hecha ese día (comer, cenar, bañarse…)."""
    id: str
    eventoId: str
    fecha: str
    hechoEn: int
    marcadoPor: str


class Evento(TypedDict, total=False):
    id: str
    titulo: str
    hora: str
    repetir: Literal["diario", "unaVez"]
    fecha: Optional[str]  # solo si repetir es "unaVez"
    icono: str
    notas: str


class Alerta(TypedDict, total=False):
    id: str
    tipo: Literal["emergencia", "zona", "bateria", "bateria_critica"]
    ts: int
    ubicacion: Optional[Ubicacion]
    atendida: bool
    atendidaPor: Optional[str]


# Qué dice cada tipo de alerta: tipo -> (emoji, texto después del nombre).
TIPOS_ALERTA: dict[str, tuple[str, str]] = {
    "emergencia": ("🚨", "pidió ayuda"),
    "zona": ("📍", "salió de su zona segura"),
    "bateria": ("🔋", "tiene poca batería (15%)"),
    "bateria_critica": ("🔋", "tiene el celular por apagarse (5%)"),
}


DETALLE_ALERTA: dict[str, str] = {
    "emergencia": "Presionó el botón de emergencia.",
    "zona": "Salió de la zona segura alrededor de su casa.",
    "bateria": "Su celular tiene poca batería. Se mandó su ubicación.",
    "bateria_critica": "Su celular está por apagarse. Esta es su última ubicación.",
}


def texto_alerta(alerta: dict, nombre: str) -> str:
    """'🚨 María pidió ayuda'"""
    emoji, texto = TIPOS_ALERTA.get(alerta.get("tipo"), TIPOS_ALERTA["emergencia"])
    return f"{emoji} {nombre} {texto}"


class Miembro(TypedDict, total=False):
    id: str  # uid del cuidador
    nombre: str
    telefono: str
    rol: Rol
    pushToken: Optional[str]


class Nota(TypedDict, total=False):
    id: str
    texto: str
    autor: str
    autorUid: str
    ts: int


# Íconos de la agenda: clave -> (emoji, nombre).
ICONOS_EVENTO: dict[str, tuple[str, str]] = {
    "comida": ("🍽️", "Comida"),
    "medico": ("🩺", "Médico"),
    "paseo": ("🚶", "Paseo"),
    "visita": ("💛", "Visita"),
    "bano": ("🚿", "Baño"),
    "dormir": ("🛏️", "Dormir"),
    "actividad": ("🧩", "Actividad"),
    "otro": ("⭐", "Otro"),
}
