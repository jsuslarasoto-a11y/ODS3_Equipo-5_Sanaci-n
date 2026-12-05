# Pantalla del menú principal
import flet as ft

from app.components import crear_cuadro


def pantalla(nav):
    datos = nav.datos
    # Solo el primer nombre para el saludo
    if datos["nombre"].strip():
        primer_nombre = datos["nombre"].split()[0]
    else:
        primer_nombre = ""
    nav.mostrar([
        ft.Text(f"Hola, {primer_nombre}", size=36, weight=ft.FontWeight.BOLD),
        ft.Text("¿Qué quieres hacer?", size=22, color=ft.Colors.GREY_700),
        ft.Row(
            [
                crear_cuadro("¿Quién soy?", ft.Icons.PERSON, ft.Colors.GREEN,
                             nav.ir_a("quien_soy")),
                crear_cuadro("Mi día", ft.Icons.CALENDAR_TODAY, ft.Colors.ORANGE,
                             nav.ir_a("mi_dia")),
            ],
            alignment=ft.MainAxisAlignment.CENTER, spacing=15,
        ),
        ft.Row(
            [
                crear_cuadro("Mi familia", ft.Icons.FAMILY_RESTROOM, ft.Colors.BLUE,
                             nav.ir_a("mi_familia")),
                crear_cuadro("Mis pastillas", ft.Icons.MEDICATION, ft.Colors.PURPLE,
                             nav.ir_a("mis_pastillas")),
            ],
            alignment=ft.MainAxisAlignment.CENTER, spacing=15,
        ),
        crear_cuadro("Necesito ayuda", ft.Icons.SOS, ft.Colors.RED,
                     nav.ir_a("necesito_ayuda"), ancho=335, alto=110),
    ])
