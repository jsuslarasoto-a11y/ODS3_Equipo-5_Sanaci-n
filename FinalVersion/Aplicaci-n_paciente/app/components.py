# Piezas visuales que se repiten en varias pantallas
import flet as ft


# --- Fábrica de botones ---
def crear_boton(texto, color, al_presionar):
    return ft.Button(
        content=ft.Text(texto, size=24),
        width=300, height=80,
        bgcolor=color, color=ft.Colors.WHITE,
        on_click=al_presionar,
    )


# --- Fábrica de cuadros con ícono ---
def crear_cuadro(texto, icono, color, al_presionar, ancho=160, alto=160):
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(icono, size=60, color=ft.Colors.WHITE),
                ft.Text(texto, size=20, weight=ft.FontWeight.BOLD,
                        color=ft.Colors.WHITE, text_align=ft.TextAlign.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        width=ancho, height=alto, bgcolor=color,
        border_radius=20, ink=True, on_click=al_presionar,
    )


# Botón de "Editar" que se repite en varias pantallas
def boton_editar(al_presionar):
    return crear_boton("✏ Editar", ft.Colors.BLUE_GREY, al_presionar)


# Botón gris de "Volver" al menú
def boton_volver(nav):
    return crear_boton("⬅ Volver", ft.Colors.GREY, nav.ir_a("inicio"))
