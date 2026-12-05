"""La base de datos: un archivo SQLite (el módulo sqlite3 viene incluido en Python).

Guarda "documentos" con las mismas rutas que usan las apps:
    pacientes/abc                  -> el paciente abc
    pacientes/abc/familiares/xyz   -> el familiar xyz del paciente abc
Cada documento es un diccionario guardado como texto JSON. La columna `coleccion` es la ruta sin
el último pedazo ("pacientes/abc/familiares"), para encontrar rápido todos los de una colección.

Además hay tablas para las cuentas, las sesiones abiertas, los códigos para recuperar
contraseñas y los intentos fallidos de inicio de sesión.
"""

import json
import sqlite3
from contextlib import contextmanager

from .errores import ErrorServidor

ESQUEMA = """
CREATE TABLE IF NOT EXISTS documentos (
    ruta       TEXT PRIMARY KEY,
    coleccion  TEXT NOT NULL,
    datos      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS documentos_por_coleccion ON documentos (coleccion);

CREATE TABLE IF NOT EXISTS cuentas (
    uid      TEXT PRIMARY KEY,
    correo   TEXT UNIQUE,          -- vacío en las cuentas anónimas (aparato del paciente)
    clave    TEXT,                 -- la contraseña cifrada, nunca la contraseña en sí
    anonima  INTEGER NOT NULL,
    creada   REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS sesiones (
    huella  TEXT PRIMARY KEY,      -- huella del token: si alguien roba el archivo, no sirve para entrar
    uid     TEXT NOT NULL,
    creada  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS recuperaciones (
    correo    TEXT PRIMARY KEY,
    huella    TEXT NOT NULL,       -- huella del código de 6 números que se manda por correo
    vence     REAL NOT NULL,
    pedido    REAL NOT NULL,
    intentos  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS intentos (
    correo  TEXT PRIMARY KEY,
    cuantos INTEGER NOT NULL,
    desde   REAL NOT NULL
);
"""


class BaseDeDatos:
    def __init__(self, archivo: str):
        self.archivo = archivo
        con = sqlite3.connect(archivo, timeout=15)
        try:
            con.executescript(ESQUEMA)  # crea las tablas si es la primera vez
        finally:
            con.close()

    @contextmanager
    def transaccion(self):
        """Abre la base para una operación completa: o se guarda todo, o nada.

        `BEGIN IMMEDIATE` aparta la base mientras dura la operación, así dos apps que guardan al
        mismo tiempo no se pisan. Los ErrorServidor sí guardan lo hecho (por ejemplo, contar un
        intento fallido de contraseña); cualquier otro error deshace todo.
        """
        con = sqlite3.connect(self.archivo, timeout=15, isolation_level=None)
        con.row_factory = sqlite3.Row
        con.execute("BEGIN IMMEDIATE")
        try:
            yield con
        except ErrorServidor:
            con.execute("COMMIT")
            raise
        except BaseException:
            con.execute("ROLLBACK")
            raise
        else:
            con.execute("COMMIT")
        finally:
            con.close()

    # ------------------------------------------------------------ documentos

    @staticmethod
    def leer(con: sqlite3.Connection, ruta: str) -> dict | None:
        fila = con.execute("SELECT datos FROM documentos WHERE ruta = ?", (ruta,)).fetchone()
        return json.loads(fila["datos"]) if fila else None

    @staticmethod
    def coleccion(con: sqlite3.Connection, ruta: str) -> list[dict]:
        """Todos los documentos de una colección, cada uno con su "id"."""
        filas = con.execute("SELECT ruta, datos FROM documentos WHERE coleccion = ?", (ruta,)).fetchall()
        return [{**json.loads(f["datos"]), "id": f["ruta"].rsplit("/", 1)[1]} for f in filas]

    @staticmethod
    def escribir(con: sqlite3.Connection, ruta: str, datos: dict):
        datos = {k: v for k, v in datos.items() if k != "id"}  # el id va en la ruta
        con.execute(
            "INSERT INTO documentos (ruta, coleccion, datos) VALUES (?, ?, ?) "
            "ON CONFLICT (ruta) DO UPDATE SET datos = excluded.datos",
            (ruta, ruta.rsplit("/", 1)[0], json.dumps(datos, ensure_ascii=False)),
        )

    @staticmethod
    def borrar(con: sqlite3.Connection, ruta: str):
        con.execute("DELETE FROM documentos WHERE ruta = ?", (ruta,))
