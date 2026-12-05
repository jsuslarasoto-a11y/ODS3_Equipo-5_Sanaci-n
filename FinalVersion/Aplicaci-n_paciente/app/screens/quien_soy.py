# Pantalla con los datos del paciente
import flet as ft

from app.components import boton_editar, boton_volver


def pantalla(nav):
    datos = nav.datos
    nav.mostrar([
        ft.Text("¿Quién soy?", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN),
        ft.Text(f"Me llamo: {datos['nombre']}", size=24),
        ft.Text(f"Tengo: {datos['edad']} años", size=24),
        ft.Text(f"Vivo en: {datos['ciudad']}", size=24),
        boton_editar(nav.ir_a("editar_perfil")),
        boton_volver(nav),
    ])
