"""Servidor de Memoria: la base de datos del programa, hecha en Python.

Guarda todo en un archivo SQLite y lo comparte por internet con las cuatro apps. También maneja
las cuentas, las sesiones, la recuperación de contraseñas por correo y las reglas de quién puede
ver o cambiar cada dato.

    python -m servidor          -> lo corre en esta computadora (http://127.0.0.1:8000)
    servidor/wsgi.py            -> lo usa PythonAnywhere para publicarlo en internet
"""
