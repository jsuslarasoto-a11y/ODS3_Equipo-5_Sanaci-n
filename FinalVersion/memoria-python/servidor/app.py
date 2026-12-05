"""Las direcciones web del servidor (hecho con Flask).

Todas reciben y contestan JSON. Las de datos necesitan el encabezado
`Authorization: Bearer <token>` que la app recibe al entrar.

    GET  /api/estado                        ¿está funcionando?
    POST /api/cuentas/crear                 {correo, contrasena}
    POST /api/cuentas/entrar                {correo, contrasena}
    POST /api/cuentas/anonima               (para el aparato del paciente)
    POST /api/cuentas/salir
    POST /api/cuentas/recuperar             {correo}               -> manda el código por correo
    POST /api/cuentas/restablecer           {correo, codigo, contrasena}
    POST /api/datos/<operacion>             leer, consultar, guardar, agregar, borrar,
                                            agregar-a-lista, quitar-de-lista
"""

import inspect
import traceback
from typing import Callable

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from . import correo, cuentas
from .base_datos import BaseDeDatos
from .configuracion import leer_config
from .datos import OPERACIONES, Operaciones
from .errores import SIN_SESION, ErrorServidor


def crear_app(config: dict | None = None, enviar_codigo: Callable[[str, str], None] | None = None) -> Flask:
    config = config or leer_config()
    db = BaseDeDatos(config["base_de_datos"])
    mandar = enviar_codigo or (lambda destino, codigo: correo.enviar_codigo(destino, codigo, config["gmail"]))
    if not enviar_codigo and not correo.correo_configurado(config["gmail"]):
        print("Aviso: Gmail no está configurado. Los códigos para recuperar contraseñas se escribirán aquí.", flush=True)

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

    @app.errorhandler(ErrorServidor)
    def error_conocido(error: ErrorServidor):
        return jsonify({"error": error.mensaje}), error.estado

    @app.errorhandler(413)
    def demasiado_grande(_error):
        return jsonify({"error": "Los datos son demasiado grandes. Usa una foto más pequeña."}), 413

    @app.errorhandler(404)
    def no_existe(_error):
        return jsonify({"error": "Esa dirección no existe en el servidor de Memoria."}), 404

    @app.errorhandler(Exception)
    def error_inesperado(error: Exception):
        if isinstance(error, HTTPException):  # por ejemplo, usar GET donde va POST
            return jsonify({"error": error.description}), error.code
        traceback.print_exception(error)
        return jsonify({"error": "Hubo un error en el servidor. Intenta de nuevo."}), 500

    def cuerpo() -> dict:
        datos = request.get_json(silent=True)
        return datos if isinstance(datos, dict) else {}

    def token() -> str | None:
        encabezado = request.headers.get("Authorization", "")
        return encabezado[7:] if encabezado.startswith("Bearer ") else None

    @app.get("/")
    def inicio():
        return "Servidor de Memoria funcionando. Las apps se conectan en /api/."

    @app.get("/api/estado")
    def estado():
        return jsonify({"ok": True, "servicio": "memoria"})

    # ---------------------------------------------------------------- cuentas

    @app.post("/api/cuentas/crear")
    def crear():
        c = cuerpo()
        with db.transaccion() as con:
            return jsonify(cuentas.crear_cuenta(con, c.get("correo"), c.get("contrasena")))

    @app.post("/api/cuentas/entrar")
    def entrar():
        c = cuerpo()
        with db.transaccion() as con:
            return jsonify(cuentas.entrar(con, c.get("correo"), c.get("contrasena")))

    @app.post("/api/cuentas/anonima")
    def anonima():
        with db.transaccion() as con:
            return jsonify(cuentas.crear_anonima(con))

    @app.post("/api/cuentas/salir")
    def salir():
        with db.transaccion() as con:
            cuentas.salir(con, token())
        return jsonify({"ok": True})

    @app.post("/api/cuentas/recuperar")
    def recuperar():
        with db.transaccion() as con:
            destino, codigo = cuentas.pedir_codigo(con, cuerpo().get("correo"))
        try:
            mandar(destino, codigo)  # fuera de la transacción: mandar el correo tarda unos segundos
        except Exception as error:
            traceback.print_exception(error)
            raise ErrorServidor("No se pudo mandar el correo. Intenta más tarde.", 502) from error
        return jsonify({"ok": True})

    @app.post("/api/cuentas/restablecer")
    def restablecer():
        c = cuerpo()
        with db.transaccion() as con:
            return jsonify(cuentas.restablecer(con, c.get("correo"), c.get("codigo"), c.get("contrasena")))

    # ------------------------------------------------------------------ datos

    @app.post("/api/datos/<operacion>")
    def datos(operacion: str):
        funcion = OPERACIONES.get(operacion)
        if not funcion:
            raise ErrorServidor("Operación desconocida.", 404)
        c = cuerpo()
        # Solo se pasan los datos que la operación espera (ruta, datos, combinar…).
        parametros = list(inspect.signature(funcion).parameters)[1:]
        argumentos = {k: v for k, v in c.items() if k in parametros}
        with db.transaccion() as con:
            u = cuentas.usuario_de_token(con, token())
            if u is None:
                raise ErrorServidor(SIN_SESION, 401)
            try:
                return jsonify(funcion(Operaciones(db, con, u), **argumentos))
            except TypeError as error:
                raise ErrorServidor("Faltan datos en la petición.") from error

    return app
