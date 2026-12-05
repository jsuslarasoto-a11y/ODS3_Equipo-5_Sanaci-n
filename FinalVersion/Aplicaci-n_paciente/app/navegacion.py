# El Navegador guarda la "page", los datos y las pantallas registradas.
# Así las pantallas no se importan entre sí (evita imports circulares):
# solo dicen nav.ir("nombre_de_pantalla").
from app.storage import guardar_datos


class Navegador:
    def __init__(self, page, datos):
        self.page = page
        self.datos = datos
        self.pantallas = {}  # nombre -> función(nav)

    # Registra una pantalla con un nombre
    def registrar(self, nombre, funcion):
        self.pantallas[nombre] = funcion

    # Va a una pantalla por su nombre
    def ir(self, nombre):
        self.pantallas[nombre](self)

    # Devuelve una función para usar directo en on_click de un botón
    def ir_a(self, nombre):
        return lambda e: self.ir(nombre)

    # Cambia lo que se ve en pantalla
    def mostrar(self, controles):
        self.page.controls.clear()
        self.page.controls.extend(controles)
        self.page.update()

    # Guarda los datos actuales en el archivo
    def guardar(self):
        guardar_datos(self.datos)
