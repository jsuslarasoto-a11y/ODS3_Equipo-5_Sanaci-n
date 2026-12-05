# Pantalla de medicinas
import flet as ft

from app.components import boton_editar, boton_volver
from app.screens.editores import editar_lista


def pantalla(nav):
    lista = []
    for p in nav.datos["pastillas"]:
        lista.append(ft.Text(f"💊 {p['nombre']}", size=26, weight=ft.FontWeight.BOLD))
        lista.append(ft.Text(f"{p.get('hora', '')} · {p.get('dosis', '')}", size=20))
    if not lista:
        lista.append(ft.Text("Aún no hay pastillas. Presiona Editar.", size=22))
    nav.mostrar([
        ft.Text("Mis pastillas", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.PURPLE),
        *lista,
        boton_editar(lambda e: editar_lista(
            nav, "Editar pastillas", ft.Colors.PURPLE, "pastillas",
            [("nombre", "Nombre de la pastilla"), ("hora", "Hora (ej. 8:00 am)"), ("dosis", "Dosis")],
            "mis_pastillas", "Agregar pastilla")),
        boton_volver(nav),
    ])
