"""Punto de entrada para PythonAnywhere (o cualquier hosting que use WSGI).

En PythonAnywhere, el archivo de configuración WSGI de tu web app solo necesita estas líneas
(cambiando TU_USUARIO):

    import sys
    sys.path.insert(0, "/home/TU_USUARIO/memoria-python")
    from servidor.wsgi import application
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from servidor.app import crear_app  # noqa: E402

application = crear_app()
