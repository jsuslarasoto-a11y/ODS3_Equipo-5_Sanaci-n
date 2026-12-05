# Leer y guardar los datos en el archivo JSON
import json

from app.config import ARCHIVO, DATOS_INICIALES


# Lee los datos del archivo; si no existe o está dañado, usa los iniciales
def cargar_datos():
    datos = json.loads(json.dumps(DATOS_INICIALES))  # copia de los iniciales
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            datos.update(json.load(f))
    except Exception:
        pass
    return datos


# Guarda los datos en el archivo
def guardar_datos(datos):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
