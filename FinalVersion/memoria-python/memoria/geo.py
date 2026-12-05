"""Distancias entre coordenadas, zonas en el mapa y enlaces de Google Maps y WhatsApp."""

import math
from urllib.parse import quote

RADIO_TIERRA_M = 6_371_000
METROS_POR_GRADO = 111_320


def distancia_metros(a: dict, b: dict) -> float:
    """Distancia en metros entre dos puntos {'lat', 'lng'} (fórmula del haversine)."""
    lat1, lat2 = math.radians(a["lat"]), math.radians(b["lat"])
    d_lat = lat2 - lat1
    d_lng = math.radians(b["lng"] - a["lng"])
    h = math.sin(d_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(d_lng / 2) ** 2
    return 2 * RADIO_TIERRA_M * math.asin(math.sqrt(h))


def puntos_de_circulo(lat: float, lng: float, radio_m: float, lados: int = 48) -> list[tuple[float, float]]:
    """Puntos (lat, lng) alrededor de un centro, para dibujar la zona segura como un polígono."""
    d_lat = radio_m / METROS_POR_GRADO
    d_lng = radio_m / (METROS_POR_GRADO * math.cos(math.radians(lat)))
    return [
        (lat + d_lat * math.sin(2 * math.pi * i / lados), lng + d_lng * math.cos(2 * math.pi * i / lados))
        for i in range(lados)
    ]


def url_como_llegar(lat: float, lng: float, a_pie: bool = False) -> str:
    """Abre Google Maps con la ruta hasta ese punto (caminando, si a_pie=True)."""
    return f"https://www.google.com/maps/dir/?api=1&destination={lat},{lng}" + ("&travelmode=walking" if a_pie else "")


def url_ver_en_mapa(lat: float, lng: float) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"


def numero_para_whatsapp(telefono: str) -> str:
    """'477 123 4567' -> '524771234567' (WhatsApp pide la lada del país; la de México es 52)."""
    digitos = "".join(c for c in telefono if c.isdigit())
    return "52" + digitos if len(digitos) == 10 else digitos


def url_whatsapp(telefono: str, texto: str) -> str:
    """Abre WhatsApp con un mensaje ya escrito para ese número; solo falta tocar Enviar."""
    return f"https://wa.me/{numero_para_whatsapp(telefono)}?text={quote(texto)}"
