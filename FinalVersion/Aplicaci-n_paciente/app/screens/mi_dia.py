# Pantalla del día: fecha de hoy automática + actividades editables
from datetime import datetime

import flet as ft

from app.components import boton_editar, boton_volver
from app.config import DIAS, MESES
from app.screens.editores import editar_lista


def pantalla(nav):
    hoy = datetime.now()
    fecha = f"Hoy es {DIAS[hoy.weekday()]} {hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}"
    actividades = [ft.Text(f"• {a['texto']}", size=24) for a in nav.datos["actividades"]]
    if not actividades:
        actividades.append(ft.Text("No hay actividades. Presiona Editar.", size=22))
    nav.mostrar([
        ft.Text("Mi día", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE),
        ft.Text(fecha, size=24, weight=ft.FontWeight.BOLD),
        ft.Text("Hoy tengo que:", size=22, color=ft.Colors.GREY_700),
        *actividades,
        boton_editar(lambda e: editar_lista(
            nav, "Editar mi día", ft.Colors.ORANGE, "actividades",
            [("texto", "Actividad")],
            "mi_dia", "Agregar actividad")),
        boton_volver(nav),
    ])
