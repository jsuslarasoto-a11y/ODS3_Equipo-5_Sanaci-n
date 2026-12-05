"""Piezas que comparten las dos apps de celular (Flet).

Al correr desde el código fuente, el núcleo `memoria` está en la carpeta de arriba; este
archivo la agrega a la ruta de Python para que `import memoria` funcione.
"""

import asyncio
import sys
from pathlib import Path

for carpeta in (Path(__file__).resolve().parent, Path(__file__).resolve().parent.parent):
    if (carpeta / "memoria").exists() and str(carpeta) not in sys.path:
        sys.path.insert(0, str(carpeta))

import flet as ft  # noqa: E402

from memoria.fotos import base64_de_foto, iniciales  # noqa: E402

COLORES_AVATAR = ["#1F5FBF", "#6A3FA0", "#B04F00", "#1E7B34", "#AD1457", "#00796B"]


async def en_hilo(funcion, *argumentos):
    """Corre una petición al servidor sin congelar la pantalla."""
    return await asyncio.to_thread(funcion, *argumentos)


def avatar(nombre: str, foto: str | None, lado: int, cuadrado: bool = False) -> ft.Control:
    """La foto de la persona o, si no hay, sus iniciales sobre un color fijo según el nombre."""
    radio = ft.BorderRadius.all(lado * (0.12 if cuadrado else 0.5))
    contenido = base64_de_foto(foto)
    if contenido:
        return ft.Image(src=contenido, width=lado, height=lado, fit=ft.BoxFit.COVER, border_radius=radio)
    color = COLORES_AVATAR[sum(map(ord, nombre or "?")) % len(COLORES_AVATAR)]
    return ft.Container(
        width=lado, height=lado, bgcolor=color, border_radius=radio, alignment=ft.Alignment.CENTER,
        content=ft.Text(iniciales(nombre or "?"), size=lado * 0.38, weight=ft.FontWeight.BOLD, color="white"),
    )


def aviso(page: ft.Page, texto: str, color: str = "#14212B"):
    page.show_dialog(ft.SnackBar(ft.Text(texto, color="white"), bgcolor=color))
