"""Las operaciones con los datos que piden las apps: leer, consultar, guardar, agregar, borrar y
cambiar listas. Todas revisan las reglas de seguridad antes de tocar nada.

Son las mismas operaciones que tiene `AlmacenDemo` (memoria/almacen_demo.py), así la clase Memoria
funciona igual con el servidor o con el modo demostración.
"""

import copy
import re
import secrets
import time
from typing import Any

from . import reglas
from .base_datos import BaseDeDatos
from .errores import SIN_PERMISO, ErrorServidor

PEDAZO_VALIDO = re.compile(r"^[A-Za-z0-9_\-]{1,80}$")
TAMANO_MAXIMO = 1_500_000  # bytes por documento (las fotos ya vienen reducidas)


def _ruta(texto: Any, documento: bool) -> str:
    """Revisa que la ruta tenga pedazos válidos: par para un documento, impar para una colección."""
    partes = str(texto or "").split("/")
    if not all(PEDAZO_VALIDO.match(p) for p in partes) or (len(partes) % 2 == 0) != documento:
        raise ErrorServidor("Ruta no válida.")
    return "/".join(partes)


def _asignar(destino: dict, campo: str, valor: Any):
    """destino["roles"]["abc"] = valor a partir de "roles.abc"."""
    *padres, ultimo = campo.split(".")
    for padre in padres:
        destino = destino.setdefault(padre, {})
    destino[ultimo] = valor


def _quitar(destino: dict, campo: str):
    *padres, ultimo = campo.split(".")
    for padre in padres:
        destino = destino.get(padre) or {}
    destino.pop(ultimo, None)


class Operaciones:
    """Una petición de una cuenta: `con` es la conexión abierta y `u` la cuenta que pide."""

    def __init__(self, db: BaseDeDatos, con, u: dict):
        self.db, self.con, self.u = db, con, u
        self._cache: dict[str, dict | None] = {}
        self.ahora_ms = int(time.time() * 1000)

    def _leer(self, ruta: str) -> dict | None:
        if ruta not in self._cache:
            self._cache[ruta] = self.db.leer(self.con, ruta)
        return self._cache[ruta]

    def _guardar(self, ruta: str, viejo: dict | None, nuevo: dict):
        if len(str(nuevo)) > TAMANO_MAXIMO:
            raise ErrorServidor("Los datos son demasiado grandes. Usa una foto más pequeña.")
        if not reglas.puede_escribir(self.u, ruta, viejo, nuevo, self._leer, self.ahora_ms):
            raise ErrorServidor(SIN_PERMISO, 403)
        self.db.escribir(self.con, ruta, nuevo)
        self._cache[ruta] = nuevo

    # ----------------------------------------------------------- operaciones

    def leer(self, ruta: str) -> dict:
        ruta = _ruta(ruta, documento=True)
        documento = self._leer(ruta)
        if documento is not None and not reglas.puede_leer(self.u, ruta, documento, self._leer):
            raise ErrorServidor(SIN_PERMISO, 403)
        return {"documento": {**documento, "id": ruta.rsplit("/", 1)[1]} if documento is not None else None}

    def consultar(self, ruta: str, ordenar_por=None, descendente=False, limite=None, desde=None, contiene=None) -> dict:
        """Una colección con filtros: desde=[campo, valor] (campo >= valor) y contiene=[lista, valor]."""
        ruta = _ruta(ruta, documento=False)
        if not reglas.puede_listar(ruta):
            raise ErrorServidor(SIN_PERMISO, 403)
        # Solo se devuelven los documentos que esta cuenta puede leer.
        lista = [d for d in self.db.coleccion(self.con, ruta)
                 if reglas.puede_leer(self.u, f"{ruta}/{d['id']}", d, self._leer)]
        if contiene:
            campo, valor = contiene
            lista = [d for d in lista if valor in (d.get(campo) or [])]
        if desde:
            campo, valor = desde
            lista = [d for d in lista if d.get(campo) is not None and d[campo] >= valor]
        if ordenar_por:
            lista.sort(key=lambda d: (d.get(ordenar_por) is None, d.get(ordenar_por) or 0), reverse=bool(descendente))
        return {"documentos": lista[:limite] if limite else lista}

    def guardar(self, ruta: str, datos: dict, combinar: bool = False) -> dict:
        ruta = _ruta(ruta, documento=True)
        viejo = self._leer(ruta)
        nuevo = {**(viejo or {}), **datos} if combinar else dict(datos)
        self._guardar(ruta, viejo, nuevo)
        return {"ok": True}

    def agregar(self, ruta: str, datos: dict) -> dict:
        nuevo_id = secrets.token_hex(10)
        self._guardar(f"{_ruta(ruta, documento=False)}/{nuevo_id}", None, dict(datos))
        return {"id": nuevo_id}

    def borrar(self, ruta: str) -> dict:
        ruta = _ruta(ruta, documento=True)
        if not reglas.puede_borrar(self.u, ruta, self._leer):
            raise ErrorServidor(SIN_PERMISO, 403)
        self.db.borrar(self.con, ruta)
        self._cache[ruta] = None
        return {"ok": True}

    def agregar_a_lista(self, ruta: str, campo: str, valor: Any, cambios: dict) -> dict:
        """Agrega `valor` a una lista sin repetirlo y cambia otros campos ("roles.abc") a la vez."""
        ruta = _ruta(ruta, documento=True)
        viejo = self._leer(ruta)
        if viejo is None:
            raise ErrorServidor("No se encontró ese dato.", 404)
        nuevo = copy.deepcopy(viejo)
        if valor not in nuevo.setdefault(campo, []):
            nuevo[campo].append(valor)
        for nombre, dato in (cambios or {}).items():
            _asignar(nuevo, nombre, dato)
        self._guardar(ruta, viejo, nuevo)
        return {"ok": True}

    def quitar_de_lista(self, ruta: str, campo: str, valor: Any, quitar: list[str] | None = None) -> dict:
        """Quita `valor` de una lista y borra otros campos ("roles.abc") a la vez."""
        ruta = _ruta(ruta, documento=True)
        viejo = self._leer(ruta)
        if viejo is None:
            raise ErrorServidor("No se encontró ese dato.", 404)
        nuevo = copy.deepcopy(viejo)
        nuevo[campo] = [x for x in nuevo.get(campo) or [] if x != valor]
        for nombre in quitar or []:
            _quitar(nuevo, nombre)
        self._guardar(ruta, viejo, nuevo)
        return {"ok": True}


OPERACIONES = {
    "leer": Operaciones.leer,
    "consultar": Operaciones.consultar,
    "guardar": Operaciones.guardar,
    "agregar": Operaciones.agregar,
    "borrar": Operaciones.borrar,
    "agregar-a-lista": Operaciones.agregar_a_lista,
    "quitar-de-lista": Operaciones.quitar_de_lista,
}
