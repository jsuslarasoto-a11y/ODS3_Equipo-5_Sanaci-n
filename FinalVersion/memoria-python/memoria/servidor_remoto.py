"""Conexión de las apps con el servidor de Memoria (la base de datos en Python, carpeta `servidor/`).

Tiene dos clases:
- `Cuenta`: crear cuenta, entrar, cuenta anónima, recuperar la contraseña y salir. Guarda el token
  que demuestra quién es la app.
- `BaseDeDatos`: leer y guardar documentos por su ruta ("pacientes/abc/familiares/xyz"). Tiene los
  mismos métodos que `AlmacenDemo`, así la clase Memoria no necesita saber cuál de los dos usa.

Solo usa `requests`, por eso funciona igual en la computadora y en el celular.
"""

from typing import Any, Callable

import requests

from .errores import ErrorMemoria

ESPERA_MAXIMA = 20  # segundos por petición


def _pedir(url: str, ruta: str, cuerpo: dict | None = None, token: str | None = None) -> dict:
    encabezados = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        respuesta = requests.post(f"{url}{ruta}", json=cuerpo or {}, headers=encabezados, timeout=ESPERA_MAXIMA)
    except requests.RequestException as error:
        raise ErrorMemoria("Sin conexión con el servidor de Memoria. Revisa tu internet.") from error
    try:
        datos = respuesta.json()
    except ValueError:
        datos = {}
    if not respuesta.ok:
        raise ErrorMemoria(datos.get("error") or f"El servidor respondió con un error ({respuesta.status_code}).")
    return datos


class Cuenta:
    """La cuenta con la que la app habla con el servidor. El token se guarda en la sesión."""

    def __init__(self, url: str, guardada: dict | None = None):
        self.url = url.rstrip("/")
        guardada = guardada or {}
        # Una sesión de otro servidor (o de la época de Firebase) no sirve aquí: se ignora.
        if guardada.get("servidor") != self.url:
            guardada = {}
        self.uid: str | None = guardada.get("uid")
        self.correo: str | None = guardada.get("correo")
        self.anonima: bool = guardada.get("anonima", False)
        self._token: str | None = guardada.get("token")
        # Se llama cada vez que cambian los datos, para guardarlos en el celular o la PC.
        self.al_cambiar: Callable[[], None] | None = None

    @property
    def con_sesion(self) -> bool:
        return bool(self.uid and self._token)

    def a_dict(self) -> dict:
        return {"servidor": self.url, "uid": self.uid, "correo": self.correo, "anonima": self.anonima,
                "token": self._token}

    def _recordar(self, datos: dict):
        self.uid, self.correo = datos["uid"], datos.get("correo")
        self.anonima, self._token = datos.get("anonima", False), datos["token"]
        if self.al_cambiar:
            self.al_cambiar()

    def crear(self, correo: str, contrasena: str):
        self._recordar(_pedir(self.url, "/api/cuentas/crear", {"correo": correo, "contrasena": contrasena}))

    def entrar(self, correo: str, contrasena: str):
        self._recordar(_pedir(self.url, "/api/cuentas/entrar", {"correo": correo, "contrasena": contrasena}))

    def entrar_anonima(self):
        self._recordar(_pedir(self.url, "/api/cuentas/anonima"))

    def recuperar_contrasena(self, correo: str):
        """El servidor manda al correo un código de 6 números para crear una contraseña nueva."""
        _pedir(self.url, "/api/cuentas/recuperar", {"correo": correo})

    def restablecer_contrasena(self, correo: str, codigo: str, nueva: str):
        """Cambia la contraseña con el código del correo y deja la sesión iniciada."""
        self._recordar(_pedir(self.url, "/api/cuentas/restablecer",
                              {"correo": correo, "codigo": codigo, "contrasena": nueva}))

    def salir(self):
        if self._token:
            try:
                _pedir(self.url, "/api/cuentas/salir", token=self._token)
            except ErrorMemoria:
                pass  # sin internet igual se cierra la sesión en este aparato
        self.uid = self.correo = self._token = None
        self.anonima = False
        if self.al_cambiar:
            self.al_cambiar()

    def token(self) -> str:
        if not self.con_sesion:
            raise ErrorMemoria("No hay sesión iniciada.")
        return self._token


class BaseDeDatos:
    """Leer y guardar documentos en el servidor, por su ruta."""

    def __init__(self, cuenta: Cuenta):
        self.cuenta = cuenta

    def _datos(self, operacion: str, **cuerpo) -> dict:
        return _pedir(self.cuenta.url, f"/api/datos/{operacion}", cuerpo, self.cuenta.token())

    def leer_doc(self, ruta: str) -> dict | None:
        return self._datos("leer", ruta=ruta)["documento"]

    def leer_coleccion(self, ruta: str, ordenar_por: str | None = None, descendente: bool = False,
                       limite: int | None = None, desde: tuple[str, Any] | None = None,
                       contiene: tuple[str, Any] | None = None) -> list[dict]:
        """Documentos de una colección. desde=("campo", valor) -> campo >= valor;
        contiene=("lista", valor) -> la lista incluye el valor."""
        return self._datos("consultar", ruta=ruta, ordenar_por=ordenar_por, descendente=descendente,
                           limite=limite, desde=desde, contiene=contiene)["documentos"]

    def guardar(self, ruta: str, datos: dict, combinar: bool = False):
        """Escribe el documento. Con combinar=True solo cambia los campos indicados."""
        self._datos("guardar", ruta=ruta, datos=datos, combinar=combinar)

    def agregar(self, ruta_coleccion: str, datos: dict) -> str:
        """Crea un documento con ID automático y devuelve ese ID."""
        return self._datos("agregar", ruta=ruta_coleccion, datos=datos)["id"]

    def borrar(self, ruta: str):
        self._datos("borrar", ruta=ruta)

    def agregar_a_lista(self, ruta: str, campo_lista: str, valor: Any, cambios: dict):
        """Agrega `valor` a una lista sin repetirlo y cambia otros campos ({"roles.abc": "familiar"})."""
        self._datos("agregar-a-lista", ruta=ruta, campo=campo_lista, valor=valor, cambios=cambios)

    def quitar_de_lista(self, ruta: str, campo_lista: str, valor: Any, quitar: list[str]):
        """Quita `valor` de una lista y borra otros campos (["roles.abc"]) en una sola operación."""
        self._datos("quitar-de-lista", ruta=ruta, campo=campo_lista, valor=valor, quitar=quitar)
