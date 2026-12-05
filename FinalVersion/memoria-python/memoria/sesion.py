"""Lo que cada app recuerda entre una vez y otra: la cuenta y el paciente.

Se guarda en un archivo por app (sesion_paciente.json y sesion_cuidador.json), así las dos
pueden abrirse en la misma computadora sin mezclarse.
"""

import json
from pathlib import Path

from .config import CARPETA_DATOS


class Sesion:
    def __init__(self, nombre_app: str, carpeta: Path | None = None):
        self.archivo = Path(carpeta or CARPETA_DATOS) / f"sesion_{nombre_app}.json"
        try:
            with open(self.archivo, encoding="utf-8") as f:
                self.datos: dict = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.datos = {}

    def get(self, clave: str, defecto=None):
        return self.datos.get(clave, defecto)

    def poner(self, clave: str, valor):
        if valor is None:
            self.datos.pop(clave, None)
        else:
            self.datos[clave] = valor
        self.guardar()

    def guardar(self):
        self.archivo.parent.mkdir(parents=True, exist_ok=True)
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(self.datos, f, ensure_ascii=False)

    def borrar_todo(self):
        self.datos = {}
        self.guardar()
