"""Corre el servidor en esta computadora:

    .venv\\Scripts\\python.exe -m servidor

Las apps de esta misma computadora se conectan en http://127.0.0.1:8000. Para publicarlo en
internet (y que los celulares lo alcancen desde cualquier red) ver docs/PUBLICAR-SERVIDOR.md.
"""

import os

from .app import crear_app
from .configuracion import leer_config

if __name__ == "__main__":
    config = leer_config()
    puerto = int(os.environ.get("PUERTO", "8000"))
    print(f"Base de datos: {config['base_de_datos']}")
    print(f"Servidor de Memoria en http://127.0.0.1:{puerto}  (Ctrl+C para detenerlo)")
    crear_app(config).run(host="0.0.0.0", port=puerto, debug=False)
