"""Fechas y horas en español, y el cálculo de las pastillas del día."""

import re
import time
from datetime import datetime, timedelta

from .config import MINUTOS_TOLERANCIA_PASTILLA

# Nombres propios en español, para no depender del idioma de la computadora.
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]

HORA_VALIDA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def ahora_ms() -> int:
    """Momento actual en milisegundos (igual que Date.now() en JavaScript)."""
    return int(time.time() * 1000)


def fecha_larga(fecha: datetime | None = None) -> str:
    """'Martes 3 de noviembre'"""
    fecha = fecha or datetime.now()
    return f"{DIAS[fecha.weekday()].capitalize()} {fecha.day} de {MESES[fecha.month - 1]}"


def dia_iso(fecha: datetime | None = None) -> str:
    """Día en formato 'AAAA-MM-DD'."""
    return (fecha or datetime.now()).strftime("%Y-%m-%d")


def dia_siguiente(fecha: datetime | None = None) -> str:
    return dia_iso((fecha or datetime.now()) + timedelta(days=1))


def inicio_del_dia(fecha: datetime | None = None) -> int:
    """Milisegundos de las 00:00 de ese día."""
    fecha = fecha or datetime.now()
    medianoche = fecha.replace(hour=0, minute=0, second=0, microsecond=0)
    return int(medianoche.timestamp() * 1000)


def hora_de(fecha: datetime | None = None) -> str:
    return (fecha or datetime.now()).strftime("%H:%M")


def desde_ms(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000)


def normalizar_hora(texto: str) -> str | None:
    """Acepta '8:00', '0800' o '08:00' y devuelve '08:00'; None si no es una hora válida."""
    partes = re.match(r"^(\d{1,2}):?(\d{2})$", texto.strip())
    if not partes:
        return None
    hora = f"{int(partes.group(1)):02d}:{partes.group(2)}"
    return hora if HORA_VALIDA.match(hora) else None


def a_minutos(hora: str) -> int:
    """'08:30' -> 510"""
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def _parte_del_dia(horas: int) -> str:
    if horas < 5:
        return "madrugada"
    if horas < 12:
        return "mañana"
    if horas < 19:
        return "tarde"
    return "noche"


def hora_amigable(hora: str) -> str:
    """'14:30' -> '2:30 de la tarde'. Más fácil de entender que el formato de 24 horas."""
    h, m = (int(x) for x in hora.split(":"))
    h12 = 12 if h % 12 == 0 else h % 12
    return f"{h12}:{m:02d} de la {_parte_del_dia(h)}"


def hora_hablada(fecha: datetime | None = None) -> str:
    """'Son las 10 y 42 de la mañana', para leerse en voz alta."""
    fecha = fecha or datetime.now()
    h12 = 12 if fecha.hour % 12 == 0 else fecha.hour % 12
    inicio = "Es la una" if h12 == 1 else f"Son las {h12}"
    minutos = f" y {fecha.minute}" if fecha.minute else ""
    return f"{inicio}{minutos} de la {_parte_del_dia(fecha.hour)}"


def momento_del_dia(fecha: datetime | None = None) -> tuple[str, str]:
    """Saludo y emoji según la hora: ('Buenos días', '☀️')."""
    parte = _parte_del_dia((fecha or datetime.now()).hour)
    if parte == "mañana":
        return "Buenos días", "☀️"
    if parte == "tarde":
        return "Buenas tardes", "🌤️"
    return "Buenas noches", "🌙"


def hace_cuanto(ms: int, ahora: int | None = None) -> str:
    """'hace 5 min', 'hace 2 h'"""
    minutos = max(0, round(((ahora or ahora_ms()) - ms) / 60000))
    if minutos < 1:
        return "justo ahora"
    if minutos < 60:
        return f"hace {minutos} min"
    horas = round(minutos / 60)
    if horas < 24:
        return f"hace {horas} h"
    dias = round(horas / 24)
    return f"hace {dias} {'día' if dias == 1 else 'días'}"


def eventos_del_dia(eventos: list[dict], fecha: datetime | None = None) -> list[dict]:
    """Actividades de ese día (las diarias y las de esa fecha), ordenadas por hora."""
    dia = dia_iso(fecha)
    del_dia = [e for e in eventos if e.get("repetir") == "diario" or e.get("fecha") == dia]
    return sorted(del_dia, key=lambda e: a_minutos(e["hora"]))


def id_toma(fecha: str, medicamento_id: str, hora: str) -> str:
    """ID predecible de una toma: si se confirma dos veces, se escribe el mismo documento."""
    return f"{fecha}_{medicamento_id}_{hora.replace(':', '')}"


def id_hecho(fecha: str, evento_id: str) -> str:
    """ID predecible de una actividad marcada como hecha ese día (igual que con las tomas)."""
    return f"{fecha}_{evento_id}"


def dosis_del_dia(medicamentos: list[dict], tomas: list[dict], ahora: datetime | None = None) -> list[dict]:
    """Cada dosis de hoy con su estado, ordenadas por hora.

    Estados: 'pendiente' (todavía no es hora), 'toca' (ya es hora), 'olvidada' (pasó la
    tolerancia sin confirmar) y 'tomada'.
    """
    ahora = ahora or datetime.now()
    dia = dia_iso(ahora)
    minutos_ahora = ahora.hour * 60 + ahora.minute
    tomas_por_id = {t["id"]: t for t in tomas}
    lista = []
    for med in medicamentos:
        if not med.get("activo", True):
            continue
        for hora in med.get("horarios", []):
            toma = tomas_por_id.get(id_toma(dia, med["id"], hora))
            minutos = a_minutos(hora)
            if toma:
                estado = "tomada"
            elif minutos_ahora < minutos:
                estado = "pendiente"
            elif minutos_ahora <= minutos + MINUTOS_TOLERANCIA_PASTILLA:
                estado = "toca"
            else:
                estado = "olvidada"
            lista.append({"medicamento": med, "hora": hora, "estado": estado, "toma": toma})
    return sorted(lista, key=lambda d: a_minutos(d["hora"]))


TEXTO_ESTADO_DOSIS = {
    "tomada": "✔ Tomada",
    "pendiente": "Más tarde",
    "toca": "⏰ Le toca ahora",
    "olvidada": "⚠ No confirmada",
}


def actividades_del_dia(eventos: list[dict], hechos: list[dict], ahora: datetime | None = None) -> list[dict]:
    """Las actividades de hoy (comer, cenar, bañarse…) con su estado, ordenadas por hora.

    Estados: 'hecha' (alguien la marcó), 'pendiente' (falta más de media hora), 'ahora' (desde 30
    minutos antes hasta 30 después de su hora) y 'paso' (ya pasó y nadie la marcó).
    """
    ahora = ahora or datetime.now()
    dia = dia_iso(ahora)
    minutos_ahora = ahora.hour * 60 + ahora.minute
    hechos_por_id = {h["id"]: h for h in hechos}
    lista = []
    for evento in eventos_del_dia(eventos, ahora):
        hecho = hechos_por_id.get(id_hecho(dia, evento["id"]))
        minutos = a_minutos(evento["hora"])
        if hecho:
            estado = "hecha"
        elif minutos_ahora < minutos - 30:
            estado = "pendiente"
        elif minutos_ahora <= minutos + 30:
            estado = "ahora"
        else:
            estado = "paso"
        lista.append({"evento": evento, "estado": estado, "hecho": hecho})
    return lista


TEXTO_ESTADO_ACTIVIDAD = {
    "hecha": "✔ Hecha",
    "pendiente": "Más tarde",
    "ahora": "⏰ Es la hora",
    "paso": "Sin marcar",
}
