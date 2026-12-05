"""Base de datos de demostración: un archivo JSON en esta computadora.

Tiene las mismas operaciones que `BaseDeDatos` (servidor_remoto.py), así el resto del programa no
necesita saber cuál de las dos está usando. Como las dos apps de escritorio leen el mismo
archivo, lo que hace el cuidador se ve en la ventana del paciente y al revés.
"""

import json
import os
import random
import string
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from .config import CARPETA_DATOS
from .semilla_demo import sembrar_demo


def _a_json(valor):
    if isinstance(valor, datetime):
        return int(valor.timestamp() * 1000)
    raise TypeError(f"No se puede guardar {type(valor).__name__}")


class AlmacenDemo:
    def __init__(self, archivo: Path | None = None):
        self.archivo = archivo or CARPETA_DATOS / "demo.json"
        if not self.archivo.exists():
            self._escribir(sembrar_demo())

    # El archivo se lee en cada operación para ver lo que guardó la otra app.
    def _leer(self) -> dict:
        for _ in range(3):
            try:
                with open(self.archivo, encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                time.sleep(0.05)  # la otra app justo lo estaba escribiendo
        return {}

    def _escribir(self, docs: dict):
        self.archivo.parent.mkdir(parents=True, exist_ok=True)
        temporal = self.archivo.with_suffix(".tmp")
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(docs, f, ensure_ascii=False, default=_a_json)
        os.replace(temporal, self.archivo)  # cambio completo: nunca queda a medias

    def leer_doc(self, ruta: str) -> dict | None:
        datos = self._leer().get(ruta)
        return {**datos, "id": ruta.rsplit("/", 1)[1]} if datos is not None else None

    def leer_coleccion(
        self,
        ruta: str,
        ordenar_por: str | None = None,
        descendente: bool = False,
        limite: int | None = None,
        desde: tuple[str, Any] | None = None,
        contiene: tuple[str, Any] | None = None,
    ) -> list[dict]:
        lista = [
            {**datos, "id": ruta_doc.rsplit("/", 1)[1]}
            for ruta_doc, datos in self._leer().items()
            if ruta_doc.rsplit("/", 1)[0] == ruta
        ]
        if contiene:
            campo, valor = contiene
            lista = [d for d in lista if valor in (d.get(campo) or [])]
        if desde:
            campo, valor = desde
            lista = [d for d in lista if d.get(campo) is not None and d[campo] >= valor]
        if ordenar_por:
            lista.sort(key=lambda d: d.get(ordenar_por) or 0, reverse=descendente)
        return lista[:limite] if limite else lista

    def guardar(self, ruta: str, datos: dict, combinar: bool = False):
        docs = self._leer()
        docs[ruta] = {**docs.get(ruta, {}), **datos} if combinar else dict(datos)
        self._escribir(docs)

    def agregar(self, ruta_coleccion: str, datos: dict) -> str:
        nuevo_id = "".join(random.choices(string.ascii_lowercase + string.digits, k=10))
        docs = self._leer()
        docs[f"{ruta_coleccion}/{nuevo_id}"] = dict(datos)
        self._escribir(docs)
        return nuevo_id

    def borrar(self, ruta: str):
        docs = self._leer()
        docs.pop(ruta, None)
        self._escribir(docs)

    def agregar_a_lista(self, ruta: str, campo_lista: str, valor: Any, cambios: dict):
        docs = self._leer()
        doc = docs[ruta]
        if valor not in doc.setdefault(campo_lista, []):
            doc[campo_lista].append(valor)
        for campo, nuevo in cambios.items():
            destino = doc
            *padres, ultimo = campo.split(".")
            for padre in padres:
                destino = destino.setdefault(padre, {})
            destino[ultimo] = nuevo
        self._escribir(docs)

    def quitar_de_lista(self, ruta: str, campo_lista: str, valor: Any, quitar: list[str]):
        docs = self._leer()
        doc = docs[ruta]
        doc[campo_lista] = [x for x in doc.get(campo_lista) or [] if x != valor]
        for campo in quitar:
            destino = doc
            *padres, ultimo = campo.split(".")
            for padre in padres:
                destino = destino.get(padre) or {}
            destino.pop(ultimo, None)
        self._escribir(docs)

    def reiniciar(self):
        """Vuelve a los datos de ejemplo originales."""
        self._escribir(sembrar_demo())
