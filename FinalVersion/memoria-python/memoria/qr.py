"""Códigos QR: qué contienen y cómo se dibujan.

Los contenidos son los mismos que usan las apps de Expo, así que un QR impreso desde
cualquier versión sirve en todas.
"""

import re

import qrcode


def qr_de_familiar(familiar_id: str) -> str:
    """El QR de un familiar solo lleva su ID: sus datos viven en la base de datos protegida."""
    return f"memoria://paciente/familia/{familiar_id}"


def qr_de_vinculo(codigo: str) -> str:
    """QR para vincular el celular del paciente."""
    return f"MEMORIA-VINCULAR:{codigo}"


def texto_identificacion(paciente: dict) -> str:
    """Texto del QR de la pulsera o tarjeta que lleva la persona, para quien la encuentre perdida.

    Es texto simple: cualquier celular lo lee con la cámara, sin la app y sin internet. A propósito no
    lleva el domicilio: quien la encuentre llama a la familia.
    """
    contacto = paciente.get("contactoPrincipal") or {}
    lineas = [f"Me llamo {paciente['nombre']}.", "Tengo Alzheimer y a veces me desoriento."]
    if contacto.get("telefono"):
        lineas.append(f"Por favor llama a {contacto['nombre']}: {contacto['telefono']}.")
    lineas.append(f"Si no contesta, llama al {paciente.get('numeroEmergencia') or '911'}.")
    lineas.append("Gracias por ayudarme.")
    return "\n".join(lineas)


def leer_qr(contenido: str) -> tuple[str, str] | None:
    """('familiar', id) o ('vinculo', codigo) según lo que diga el QR; None si no es de Memoria."""
    familiar = re.match(r"^memoria://paciente/familia/([\w-]+)$", contenido)
    if familiar:
        return "familiar", familiar.group(1)
    vinculo = re.match(r"^MEMORIA-VINCULAR:([A-Z0-9]+)$", contenido)
    if vinculo:
        return "vinculo", vinculo.group(1)
    return None


def matriz_qr(contenido: str) -> list[list[bool]]:
    """Cuadrícula del QR: True es un cuadrito negro. Incluye un margen blanco de 2."""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2)
    qr.add_data(contenido)
    qr.make(fit=True)
    return qr.get_matrix()


def svg_qr(contenido: str, pixeles: int = 240) -> str:
    """El QR como texto SVG: se puede mostrar en Flet o insertar en una página para imprimir."""
    matriz = matriz_qr(contenido)
    tamano = len(matriz)
    trazo = "".join(
        f"M{col} {fila}h1v1h-1z"
        for fila, renglon in enumerate(matriz)
        for col, negro in enumerate(renglon)
        if negro
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{pixeles}" height="{pixeles}" '
        f'viewBox="0 0 {tamano} {tamano}" shape-rendering="crispEdges">'
        f'<rect width="{tamano}" height="{tamano}" fill="#fff"/>'
        f'<path d="{trazo}" fill="#000"/></svg>'
    )
