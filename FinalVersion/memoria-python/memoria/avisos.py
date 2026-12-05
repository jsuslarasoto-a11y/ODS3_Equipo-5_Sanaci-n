"""Revisiones automáticas para avisar al equipo de cuidado: zona segura, batería y celular sin señal.

Son funciones puras (no leen ni guardan nada), así se pueden probar fácilmente. Las usa
`Memoria.reportar_ubicacion` y las pantallas del cuidador.
"""

from .config import BATERIA_BAJA, BATERIA_CRITICA, BATERIA_RECUPERADA, MINUTOS_SIN_UBICACION
from .fechas import ahora_ms
from .geo import distancia_metros


def fuera_de_zona(zona: dict | None, ubicacion: dict | None) -> bool | None:
    """True si la ubicación está fuera de la zona segura; None si no hay zona activa o ubicación."""
    if not zona or not zona.get("activa", True) or not ubicacion:
        return None
    return distancia_metros(zona, ubicacion) > zona["radio"]


def revisar_bateria(nivel: float | None, anterior: str | None) -> tuple[str | None, str | None]:
    """Devuelve (estado nuevo, alerta a crear).

    Estados: None (bien), "baja" (ya se avisó con 15%) y "critica" (ya se avisó con 5%). Se avisa una
    sola vez por nivel, y al cargar el celular arriba de 25% se vuelve a empezar.
    """
    if nivel is None:
        return anterior, None
    if nivel <= BATERIA_CRITICA:
        return "critica", None if anterior == "critica" else "bateria_critica"
    if nivel <= BATERIA_BAJA:
        if anterior in ("baja", "critica"):
            return anterior, None
        return "baja", "bateria"
    if nivel >= BATERIA_RECUPERADA:
        return None, None
    return anterior, None


def minutos_sin_ubicacion(paciente: dict, ahora: int | None = None) -> int | None:
    """Minutos desde la última ubicación, solo si pasan del límite y hay un celular vinculado."""
    ubicacion = paciente.get("ubicacion")
    if not paciente.get("dispositivoUid") or not ubicacion:
        return None
    minutos = ((ahora or ahora_ms()) - ubicacion["ts"]) // 60_000
    return int(minutos) if minutos >= MINUTOS_SIN_UBICACION else None


def distancia_a_casa(paciente: dict, ubicacion: dict | None) -> float | None:
    """Metros entre la ubicación y la casa (el centro de la zona segura), si se conocen las dos."""
    casa = paciente.get("zonaSegura")
    if not casa or not ubicacion:
        return None
    return distancia_metros(casa, ubicacion)


def distancia_en_palabras(metros: float) -> str:
    if metros < 1000:
        return f"{round(metros / 10) * 10} metros"
    kilometros = metros / 1000
    return f"{kilometros:.1f} kilómetros".replace(".0 ", " ")
