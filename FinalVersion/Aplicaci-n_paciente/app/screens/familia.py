# Pantalla de la familia
import flet as ft

from app.components import boton_editar, boton_volver
from app.screens.editores import editar_lista


def pantalla(nav):
    personas = []
    for f in nav.datos["familiares"]:
        personas.append(ft.Text(f["nombre"], size=26, weight=ft.FontWeight.BOLD))
        personas.append(ft.Text(f"{f.get('parentesco', '')} · 📞 {f.get('tel', '')}", size=20))
    if not personas:
        personas.append(ft.Text("Aún no hay familiares. Presiona Editar.", size=22))
    nav.mostrar([
        ft.Text("Mi familia", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE),
        *personas,
        boton_editar(lambda e: editar_lista(
            nav, "Editar familia", ft.Colors.BLUE, "familiares",
            [("nombre", "Nombre"), ("parentesco", "Parentesco (ej. Hija)"), ("tel", "Teléfono")],
            "mi_familia", "Agregar familiar")),
        boton_volver(nav),
    ])
