# Pantallas de edición: una para el perfil y un editor genérico para listas
import flet as ft

from app.components import crear_boton


# Editor para datos sueltos: nombre, edad y ciudad
def editar_perfil(nav):
    datos = nav.datos
    campos = {
        "nombre": ft.TextField(label="Nombre completo", value=datos["nombre"], width=340),
        "edad": ft.TextField(label="Edad", value=datos["edad"], width=340),
        "ciudad": ft.TextField(label="Ciudad donde vive", value=datos["ciudad"], width=340),
    }

    def guardar(e):
        # Copia lo escrito en cada campo a los datos y lo guarda en el archivo
        for clave, campo in campos.items():
            datos[clave] = campo.value.strip()
        nav.guardar()
        nav.ir("quien_soy")

    nav.mostrar([
        ft.Text("Editar mis datos", size=32, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN),
        *campos.values(),
        crear_boton("💾 Guardar", ft.Colors.GREEN, guardar),
        crear_boton("Cancelar", ft.Colors.GREY, nav.ir_a("quien_soy")),
    ])


# Editor para listas (familiares, pastillas, emergencia, actividades)
#   clave: qué lista de "datos" se edita
#   definicion: lista de (campo, etiqueta) que tiene cada elemento
#   regresar: NOMBRE de la pantalla a la que se vuelve al guardar o cancelar
def editar_lista(nav, titulo, color, clave, definicion, regresar, texto_agregar):
    datos = nav.datos
    # Copia de trabajo: los datos reales no cambian hasta presionar Guardar
    trabajo = [dict(item) for item in datos[clave]]

    # Cada vez que se escribe en un campo, se actualiza la copia de trabajo
    def al_cambiar(item, campo):
        def cambiar(e):
            item[campo] = e.control.value
        return cambiar

    # Quita un elemento de la lista y vuelve a dibujar
    def quitar(item):
        def hacer(e):
            trabajo[:] = [i for i in trabajo if i is not item]
            dibujar()
        return hacer

    # Agrega un elemento vacío y vuelve a dibujar
    def agregar(e):
        trabajo.append({campo: "" for campo, _ in definicion})
        dibujar()

    # Guarda la copia de trabajo (ignorando elementos totalmente vacíos)
    def guardar(e):
        datos[clave] = [i for i in trabajo if any(v.strip() for v in i.values())]
        nav.guardar()
        nav.ir(regresar)

    # Dibuja la pantalla con una tarjeta por cada elemento
    def dibujar():
        tarjetas = []
        for item in trabajo:
            campos = [
                ft.TextField(label=etiqueta, value=item.get(campo, ""),
                             width=320, on_change=al_cambiar(item, campo))
                for campo, etiqueta in definicion
            ]
            tarjetas.append(
                ft.Container(
                    content=ft.Column([
                        *campos,
                        ft.Row(
                            [ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED,
                                           tooltip="Borrar", on_click=quitar(item))],
                            alignment=ft.MainAxisAlignment.END,
                        ),
                    ]),
                    padding=10, bgcolor=ft.Colors.GREY_100,
                    border_radius=15, width=340,
                )
            )
        nav.mostrar([
            ft.Text(titulo, size=32, weight=ft.FontWeight.BOLD, color=color),
            *tarjetas,
            ft.Button(
                content=ft.Text("➕ " + texto_agregar, size=20),
                width=300, height=60,
                bgcolor=color, color=ft.Colors.WHITE,
                on_click=agregar,
            ),
            crear_boton("💾 Guardar", ft.Colors.GREEN, guardar),
            crear_boton("Cancelar", ft.Colors.GREY, nav.ir_a(regresar)),
        ])

    dibujar()
