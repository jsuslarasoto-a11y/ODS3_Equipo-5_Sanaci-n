"""Fotos: se guardan dentro de la base de datos como texto (JPEG en base64).

Se reducen a 480 px para que cada una pese unos 30-60 KB: Firestore permite hasta 1 MB por
documento y así no hace falta un servicio aparte para guardar imágenes.
"""

import base64
import io

try:  # Pillow puede no estar en algún celular; sin él solo se aceptan fotos pequeñas.
    from PIL import Image
except ImportError:
    Image = None

PREFIJO = "data:image/jpeg;base64,"
LADO_MAXIMO = 480
LIMITE_SIN_PILLOW = 600_000  # bytes


def preparar_foto(contenido: bytes) -> str:
    """Recibe los bytes de una foto (JPG, PNG…) y devuelve el texto listo para guardar."""
    if Image is None:
        if len(contenido) > LIMITE_SIN_PILLOW:
            raise ValueError("La foto es muy pesada. Elige una más pequeña.")
        return PREFIJO + base64.b64encode(contenido).decode()

    imagen = Image.open(io.BytesIO(contenido)).convert("RGB")
    # Recorte cuadrado al centro, como en las apps de Expo.
    lado = min(imagen.size)
    x = (imagen.width - lado) // 2
    y = (imagen.height - lado) // 2
    imagen = imagen.crop((x, y, x + lado, y + lado))
    imagen.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
    salida = io.BytesIO()
    imagen.save(salida, format="JPEG", quality=60)
    return PREFIJO + base64.b64encode(salida.getvalue()).decode()


def bytes_de_foto(foto: str | None) -> bytes | None:
    """Convierte el texto guardado de vuelta a bytes de imagen."""
    if not foto:
        return None
    _, _, datos = foto.partition("base64,")
    return base64.b64decode(datos or foto)


def base64_de_foto(foto: str | None) -> str | None:
    """Solo la parte base64 (sin 'data:image/jpeg;base64,'), como la pide Flet."""
    if not foto:
        return None
    return foto.partition("base64,")[2] or foto


def iniciales(nombre: str) -> str:
    partes = nombre.split()[:2]
    return "".join(p[0].upper() for p in partes) or "?"
