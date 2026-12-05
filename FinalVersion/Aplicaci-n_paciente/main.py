# Punto de entrada: aquí solo se arranca la app.
# Para correrla:  flet run main.py   (o)   python main.py
import flet as ft

from app.storage import cargar_datos
from app.navegacion import Navegador
from app.screens import PANTALLAS


# Flet llama a esta función al abrir la app y le pasa "page" (la pantalla)
def main(page: ft.Page):
    page.title = "APP PACIENTE"
    page.window.width = 390
    page.window.height = 844
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Cargamos los datos guardados y creamos el "navegador" que los comparte
    nav = Navegador(page, cargar_datos())

    # Registramos todas las pantallas para poder ir de una a otra por nombre
    for nombre, funcion in PANTALLAS.items():
        nav.registrar(nombre, funcion)

    # Arrancar en el menú
    nav.ir("inicio")


if __name__ == "__main__":
    ft.run(main)
