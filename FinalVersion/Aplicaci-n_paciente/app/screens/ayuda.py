# Pantalla con los contactos de emergencia
import flet as ft

from app.components import boton_editar, boton_volver
from app.screens.editores import editar_lista


def pantalla(nav):
    contactos = []
    for c in nav.datos["emergencia"]:
        contactos.append(ft.Text(c["nombre"], size=30, weight=ft.FontWeight.BOLD))
        contactos.append(ft.Text(f"📞 {c['tel']}", size=30))
    if not contactos:
        contactos.append(ft.Text("Aún no hay contactos. Presiona Editar.", size=22))
    nav.mostrar([
        ft.Text("Necesito ayuda", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.RED),
        ft.Text("Llama a tu cuidador:", size=24),
        *contactos,
        boton_editar(lambda e: editar_lista(
            nav, "Editar contactos", ft.Colors.RED, "emergencia",
            [("nombre", "Nombre"), ("tel", "Teléfono")],
            "necesito_ayuda", "Agregar contacto")),
        boton_volver(nav),
    ])
