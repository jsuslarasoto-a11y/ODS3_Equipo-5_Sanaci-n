"""Ajustes del servidor: dónde está la base de datos y la cuenta de Gmail para mandar correos.

Se leen de `servidor/config_servidor.json`, que no se comparte porque tiene la contraseña de
aplicación de Gmail. Hay un ejemplo en `servidor/config_servidor.ejemplo.json`.
"""

import json
import os
from pathlib import Path

CARPETA = Path(__file__).resolve().parent


def leer_config() -> dict:
    archivo = Path(os.environ.get("MEMORIA_CONFIG_SERVIDOR") or CARPETA / "config_servidor.json")
    datos = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else {}
    # La base de datos va junto al servidor, salvo que se indique otra ruta.
    base = Path(datos.get("base_de_datos") or "memoria.db")
    datos["base_de_datos"] = str(base if base.is_absolute() else CARPETA / base)
    datos.setdefault("gmail", {})
    return datos
