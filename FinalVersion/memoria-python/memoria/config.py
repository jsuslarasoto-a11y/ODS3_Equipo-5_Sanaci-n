"""Ajustes generales del programa.

La dirección del servidor de Memoria (la base de datos en Python, carpeta `servidor/`) se lee de
`config.json`. Si no hay dirección (o la variable de entorno MEMORIA_DEMO vale 1), el programa
funciona en MODO DEMOSTRACIÓN: guarda todo en un archivo de esta computadora con datos de ejemplo,
sin internet.
"""

import json
import os
from pathlib import Path

CARPETA_PAQUETE = Path(__file__).resolve().parent
RAIZ_PROYECTO = CARPETA_PAQUETE.parent


def _leer_config() -> dict:
    # Se busca primero junto al paquete (así viaja dentro de la app del celular)
    # y después en la raíz del proyecto.
    for carpeta in (CARPETA_PAQUETE, RAIZ_PROYECTO):
        archivo = carpeta / "config.json"
        if archivo.exists():
            with open(archivo, encoding="utf-8") as f:
                return json.load(f)
    return {}


_config = _leer_config()

# Dirección del servidor, por ejemplo "https://tuusuario.pythonanywhere.com". La variable de entorno
# MEMORIA_SERVIDOR la reemplaza (la usan las pruebas).
SERVIDOR_URL: str = (os.environ.get("MEMORIA_SERVIDOR") or (_config.get("servidor") or {}).get("url") or "").rstrip("/")

MODO_DEMO: bool = os.environ.get("MEMORIA_DEMO") == "1" or not SERVIDOR_URL

# Quién es responsable de los datos personales (aparece en el aviso de privacidad).
_privacidad = _config.get("privacidad") or {}
RESPONSABLE_DATOS: str = _privacidad.get("responsable") or "[Nombre del responsable de los datos]"
CORREO_PRIVACIDAD: str = _privacidad.get("correo") or "[correo de contacto]"

# Carpeta donde se guardan la sesión y los datos de demostración.
# En el celular, Flet indica la carpeta privada de la app con FLET_APP_STORAGE_DATA.
CARPETA_DATOS = Path(os.environ.get("FLET_APP_STORAGE_DATA") or Path.home() / ".memoria")

# Ajustes para México.
NUMERO_EMERGENCIA = "911"

# Minutos después de la hora en que una pastilla sin confirmar cuenta como olvidada.
MINUTOS_TOLERANCIA_PASTILLA = 30

# Los códigos para vincular el celular del paciente o invitar cuidadores vencen en estas horas.
HORAS_VIGENCIA_CODIGO = 24

# Cada cuántos segundos la app del cuidador revisa alertas y ubicación. Cada revisión es una
# petición al servidor: no lo bajes demasiado.
SEGUNDOS_ACTUALIZACION = 10

# Batería del celular del paciente (de 0 a 1): con 15% se avisa al equipo, con 5% se avisa que está
# por apagarse (las dos veces con la ubicación). Al volver a 25% se reinician los avisos.
BATERIA_BAJA = 0.15
BATERIA_CRITICA = 0.05
BATERIA_RECUPERADA = 0.25

# Si la última ubicación tiene más de estos minutos, se avisa al cuidador (celular apagado o sin señal).
MINUTOS_SIN_UBICACION = 30

# Radio de la zona segura alrededor de la casa, en metros, si no se elige otro.
RADIO_ZONA_PREDETERMINADO = 300
