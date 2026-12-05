"""Todo lo que las apps pueden hacer con los datos, en un solo lugar.

Cada app crea su propio objeto:
    memoria = Memoria("paciente")   # app de la persona con Alzheimer
    memoria = Memoria("cuidador")   # app de familiares, médicos y vecinos

Por dentro usa el servidor de Memoria (servidor_remoto.py: la base de datos en Python) o, en modo
demostración, un archivo local (almacen_demo.py). Las pantallas no necesitan saber cuál de los dos es.
"""

import random
from datetime import datetime, timedelta
from pathlib import Path

from . import avisos
from .almacen_demo import AlmacenDemo
from .config import HORAS_VIGENCIA_CODIGO, MODO_DEMO, NUMERO_EMERGENCIA, SERVIDOR_URL
from .errores import ErrorMemoria
from .fechas import ahora_ms, dia_iso, id_hecho, id_toma, inicio_del_dia
from .privacidad import VERSION_AVISO
from .semilla_demo import ID_PACIENTE_DEMO, UID_CUIDADOR_DEMO, UID_DISPOSITIVO_DEMO
from .servidor_remoto import BaseDeDatos, Cuenta
from .sesion import Sesion

# Sin 0/O ni 1/I para que no se confundan al dictar el código.
LETRAS_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def rutas_de(pid: str) -> dict[str, str]:
    """Las colecciones de un paciente."""
    base = f"pacientes/{pid}"
    return {
        "paciente": base,
        "familiares": f"{base}/familiares",
        "medicamentos": f"{base}/medicamentos",
        "tomas": f"{base}/tomas",
        "agenda": f"{base}/agenda",
        "hechos": f"{base}/hechos",
        "alertas": f"{base}/alertas",
        "recorrido": f"{base}/recorrido",
        "equipo": f"{base}/equipo",
        "bitacora": f"{base}/bitacora",
    }


class Memoria:
    def __init__(self, app: str, carpeta_datos: Path | None = None):
        """`carpeta_datos` cambia dónde se guarda la sesión (lo usan las pruebas)."""
        if app not in ("paciente", "cuidador"):
            raise ValueError("app debe ser 'paciente' o 'cuidador'")
        self.app = app
        self.sesion = Sesion(app, carpeta_datos)
        self.modo_demo = MODO_DEMO
        self._ultimo_punto: dict | None = None
        if MODO_DEMO:
            self.cuenta = None
            self.db = AlmacenDemo(Path(carpeta_datos) / "demo.json" if carpeta_datos else None)
        else:
            guardada = self.sesion.get("cuenta")
            self.cuenta = Cuenta(SERVIDOR_URL, guardada)
            if guardada and not self.cuenta.con_sesion:
                # La sesión era de otro servidor (o de la versión con Firebase): se empieza de cero.
                self.sesion.borrar_todo()
            self.cuenta.al_cambiar = lambda: self.sesion.poner("cuenta", self.cuenta.a_dict())
            self.db = BaseDeDatos(self.cuenta)

    # ------------------------------------------------------------------ cuentas

    @property
    def uid(self) -> str | None:
        if self.modo_demo:
            return UID_CUIDADOR_DEMO if self.app == "cuidador" else UID_DISPOSITIVO_DEMO
        return self.cuenta.uid if self.cuenta.con_sesion else None

    @property
    def cuidador_con_sesion(self) -> bool:
        """Hay un cuidador con su cuenta de correo (no la anónima del paciente)."""
        if self.modo_demo:
            return True
        return self.cuenta.con_sesion and not self.cuenta.anonima

    def registrar_cuidador(self, nombre: str, telefono: str, correo: str, contrasena: str, acepta_aviso: bool):
        if not nombre.strip():
            raise ErrorMemoria("Escribe tu nombre.")
        if not acepta_aviso:
            raise ErrorMemoria("Para crear tu cuenta, lee y acepta el aviso de privacidad.")
        self.cuenta.crear(correo, contrasena)
        self.db.guardar(f"cuidadores/{self.uid}", {
            "nombre": nombre.strip(), "telefono": telefono.strip(),
            "avisoAceptado": {"version": VERSION_AVISO, "fecha": ahora_ms()},
        })

    def iniciar_sesion(self, correo: str, contrasena: str):
        self.cuenta.entrar(correo, contrasena)

    def recuperar_contrasena(self, correo: str):
        """El servidor manda al correo un código de 6 números."""
        if not correo.strip():
            raise ErrorMemoria("Escribe el correo de tu cuenta.")
        self.cuenta.recuperar_contrasena(correo)

    def restablecer_contrasena(self, correo: str, codigo: str, nueva: str):
        """Crea la contraseña nueva con el código del correo y deja la sesión iniciada."""
        self.cuenta.restablecer_contrasena(correo, codigo, nueva)

    def cerrar_sesion(self):
        if self.cuenta:
            self.cuenta.salir()
        self.sesion.borrar_todo()

    def perfil(self) -> dict:
        return self.db.leer_doc(f"cuidadores/{self.uid}") or {"nombre": "Cuidador", "telefono": ""}

    def aviso_pendiente(self, perfil: dict) -> bool:
        """True si este cuidador no ha aceptado la versión actual del aviso de privacidad."""
        return (perfil.get("avisoAceptado") or {}).get("version") != VERSION_AVISO

    def aceptar_aviso(self):
        self.db.guardar(f"cuidadores/{self.uid}", {"avisoAceptado": {"version": VERSION_AVISO, "fecha": ahora_ms()}},
                        combinar=True)

    def asegurar_sesion_dispositivo(self):
        """El celular o la PC del paciente usa una cuenta anónima: la persona no escribe nada."""
        if not self.modo_demo and not self.cuenta.con_sesion:
            self.cuenta.entrar_anonima()

    # ---------------------------------------------------------------- pacientes

    @property
    def paciente_id(self) -> str | None:
        """Paciente de esta app: el vinculado (app del paciente) o el elegido (app del cuidador)."""
        if self.app == "paciente":
            return ID_PACIENTE_DEMO if self.modo_demo else self.sesion.get("paciente_id")
        return self.sesion.get("paciente_elegido")

    def mis_pacientes(self) -> list[dict]:
        if not self.uid:
            return []
        return self.db.leer_coleccion("pacientes", contiene=("cuidadores", self.uid))

    def paciente_actual(self) -> dict | None:
        """Paciente activo del cuidador: el elegido o, si no hay, el primero de su lista."""
        pacientes = self.mis_pacientes()
        elegido = next((p for p in pacientes if p["id"] == self.paciente_id), None)
        if not elegido and pacientes:
            elegido = pacientes[0]
            self.sesion.poner("paciente_elegido", elegido["id"])
        return elegido

    def elegir_paciente(self, pid: str | None):
        self.sesion.poner("paciente_elegido", pid)

    def leer_paciente(self, pid: str) -> dict | None:
        return self.db.leer_doc(rutas_de(pid)["paciente"])

    def crear_paciente(self, nombre: str, telefono: str = "") -> str:
        """Registra a la persona que se cuida. Quien la registra acepta el aviso de privacidad por ella
        (como su familiar o tutor) y queda como su primer cuidador, con rol de familiar."""
        if not nombre.strip():
            raise ErrorMemoria("Escribe el nombre de la persona.")
        perfil = self.perfil()
        pid = self.db.agregar("pacientes", {
            "nombre": nombre.strip(),
            "telefono": telefono.strip(),
            "foto": None,
            "contactoPrincipal": (
                {"nombre": perfil["nombre"], "telefono": perfil["telefono"]} if perfil.get("telefono") else None
            ),
            "numeroEmergencia": NUMERO_EMERGENCIA,
            "cuidadores": [self.uid],
            "roles": {self.uid: "familiar"},
            "dispositivoUid": None,
            "ubicacion": None,
            "bateria": None,
            "zonaSegura": None,
            "domicilio": None,
            "fueraDeZona": False,
            "avisoBateria": None,
            "consentimiento": {"por": self.uid, "fecha": ahora_ms(), "version": VERSION_AVISO},
            "creado": ahora_ms(),
        })
        self.guardar_miembro(pid, {"nombre": perfil["nombre"], "telefono": perfil.get("telefono", ""), "rol": "familiar"})
        self.elegir_paciente(pid)
        return pid

    def actualizar_paciente(self, pid: str, cambios: dict):
        self.db.guardar(rutas_de(pid)["paciente"], cambios, combinar=True)

    def rol_en(self, paciente: dict) -> str | None:
        return (paciente.get("roles") or {}).get(self.uid)

    def puede_editar(self, paciente: dict) -> bool:
        """Familiares y médicos pueden editar; vecinos y amigos solo ven."""
        return self.rol_en(paciente) in ("familiar", "medico")

    def es_familiar(self, paciente: dict) -> bool:
        return self.rol_en(paciente) == "familiar"

    def equipo(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["equipo"], ordenar_por="nombre")

    def guardar_miembro(self, pid: str, datos: dict):
        self.db.guardar(f"{rutas_de(pid)['equipo']}/{self.uid}", datos, combinar=True)

    # ------------------------------------- equipo: invitar, quitar y salir

    def crear_codigo(self, pid: str, nombre_paciente: str, tipo: str, rol: str = "familiar") -> str:
        """Código de 6 letras. tipo='dispositivo' vincula el celular del paciente; 'cuidador' invita."""
        for intento in range(3):
            codigo = "".join(random.choices(LETRAS_CODIGO, k=6))
            try:
                self.db.guardar(f"vinculos/{codigo}", {
                    "tipo": tipo,
                    "pacienteId": pid,
                    "nombrePaciente": nombre_paciente,
                    "rol": rol if tipo == "cuidador" else None,
                    "expiraMs": ahora_ms() + HORAS_VIGENCIA_CODIGO * 3_600_000,
                })
                return codigo
            except ErrorMemoria:
                if intento == 2:  # si el código ya existía, el servidor lo rechaza: se prueba otro
                    raise
        raise ErrorMemoria("No se pudo crear el código.")

    def _leer_codigo(self, codigo: str, tipo: str) -> dict:
        codigo = codigo.strip().upper()
        vinculo = self.db.leer_doc(f"vinculos/{codigo}") if codigo.isalnum() else None
        if not vinculo or vinculo.get("tipo") != tipo:
            raise ErrorMemoria("El código no es válido. Revisa que esté bien escrito.")
        if vinculo.get("expiraMs", 0) < ahora_ms():
            raise ErrorMemoria("El código ya venció. Pide uno nuevo.")
        return {**vinculo, "id": codigo}

    def unirse_como_cuidador(self, codigo: str) -> str:
        vinculo = self._leer_codigo(codigo, "cuidador")
        pid, rol = vinculo["pacienteId"], vinculo.get("rol") or "familiar"
        self.db.agregar_a_lista(
            rutas_de(pid)["paciente"], "cuidadores", self.uid,
            {f"roles.{self.uid}": rol, "codigoUsado": vinculo["id"]},
        )
        perfil = self.perfil()
        self.guardar_miembro(pid, {"nombre": perfil["nombre"], "telefono": perfil.get("telefono", ""), "rol": rol})
        self.elegir_paciente(pid)
        return pid

    def quitar_del_equipo(self, pid: str, uid_miembro: str):
        """Saca a alguien del equipo de cuidado (o a ti mismo). Solo un familiar puede quitar a otros,
        y el paciente siempre debe quedarse con al menos un familiar."""
        paciente = self.leer_paciente(pid)
        if not paciente or uid_miembro not in (paciente.get("cuidadores") or []):
            raise ErrorMemoria("Esa persona ya no está en el equipo.")
        roles = paciente.get("roles") or {}
        if uid_miembro != self.uid and roles.get(self.uid) != "familiar":
            raise ErrorMemoria("Solo un familiar puede quitar a alguien del equipo.")
        quedan = [c for c in paciente["cuidadores"] if c != uid_miembro and roles.get(c) == "familiar"]
        if not quedan:
            raise ErrorMemoria("El equipo necesita al menos un familiar. Invita a otro familiar antes de "
                               + ("salir." if uid_miembro == self.uid else "quitar a esta persona."))
        self.db.quitar_de_lista(rutas_de(pid)["paciente"], "cuidadores", uid_miembro, [f"roles.{uid_miembro}"])
        self.db.borrar(f"{rutas_de(pid)['equipo']}/{uid_miembro}")
        if uid_miembro == self.uid and self.paciente_id == pid:
            self.elegir_paciente(None)

    def dejar_de_cuidar(self, pid: str):
        """Salir del equipo de esta persona. Los demás la siguen cuidando; puedes volver con un código."""
        self.quitar_del_equipo(pid, self.uid)

    # ----------------------------------------- aparato del paciente

    def vincular_dispositivo(self, codigo: str) -> str:
        """Conecta el celular o la PC del paciente con su perfil."""
        if self.modo_demo:
            return ID_PACIENTE_DEMO
        self.asegurar_sesion_dispositivo()
        vinculo = self._leer_codigo(codigo, "dispositivo")
        pid = vinculo["pacienteId"]
        self.db.guardar(
            rutas_de(pid)["paciente"],
            {"dispositivoUid": self.uid, "codigoUsado": vinculo["id"]},
            combinar=True,
        )
        self.sesion.poner("paciente_id", pid)
        return pid

    def desvincular_dispositivo(self):
        """En el aparato del paciente: olvidar a qué paciente estaba conectado."""
        self.sesion.poner("paciente_id", None)

    def desvincular_celular(self, pid: str):
        """Desde la app del cuidador: el celular del paciente deja de estar conectado."""
        self.actualizar_paciente(pid, {"dispositivoUid": None})

    # ------------------------------------------- ubicación, zona y batería

    def reportar_ubicacion(self, pid: str, lat: float, lng: float, precision=None, bateria=None) -> list[str]:
        """Guarda la posición y la batería. Si la persona salió de su zona segura o la batería está muy
        baja, crea una alerta con la ubicación para el equipo. Devuelve los tipos de alerta creados."""
        ubicacion = {"lat": lat, "lng": lng, "precision": precision, "ts": ahora_ms()}
        paciente = self.leer_paciente(pid) or {}
        cambios: dict = {"ubicacion": ubicacion, "bateria": bateria}
        alertas = []
        fuera = avisos.fuera_de_zona(paciente.get("zonaSegura"), ubicacion)
        if fuera is not None:
            if fuera and not paciente.get("fueraDeZona"):
                alertas.append("zona")  # solo al salir, no cada vez que manda su ubicación estando fuera
            cambios["fueraDeZona"] = fuera
        estado_bateria, alerta_bateria = avisos.revisar_bateria(bateria, paciente.get("avisoBateria"))
        if estado_bateria != paciente.get("avisoBateria"):
            cambios["avisoBateria"] = estado_bateria
        if alerta_bateria:
            alertas.append(alerta_bateria)
        self.db.guardar(rutas_de(pid)["paciente"], cambios, combinar=True)
        for tipo in alertas:
            self._crear_alerta(pid, tipo, ubicacion)
        # Al recorrido solo se agrega un punto si se movió o pasó un rato, para no llenar la base.
        anterior = self._ultimo_punto
        if not anterior or avisos.distancia_metros(anterior, ubicacion) > 25 or ubicacion["ts"] - anterior["ts"] > 600_000:
            self._ultimo_punto = ubicacion
            self.db.agregar(rutas_de(pid)["recorrido"], {"lat": lat, "lng": lng, "ts": ubicacion["ts"]})
        return alertas

    def recorrido_de_hoy(self, pid: str, despues_de: int | None = None) -> list[dict]:
        """Puntos de hoy. Con despues_de (ms) trae solo los nuevos, para leer menos."""
        desde = max(inicio_del_dia(), (despues_de or 0) + 1)
        return self.db.leer_coleccion(rutas_de(pid)["recorrido"], desde=("ts", desde), ordenar_por="ts")

    def guardar_zona_segura(self, pid: str, lat: float, lng: float, radio: int, activa: bool = True):
        """La casa de la persona y el radio, en metros, dentro del cual se considera segura."""
        if radio < 50:
            raise ErrorMemoria("El radio de la zona segura debe ser de al menos 50 metros.")
        self.actualizar_paciente(pid, {"zonaSegura": {"lat": lat, "lng": lng, "radio": int(radio), "activa": activa}})

    def guardar_domicilio(self, pid: str, direccion: str, foto: str | None):
        self.actualizar_paciente(pid, {"domicilio": {"direccion": direccion.strip(), "foto": foto}})

    # ------------------------------------------- pastillas y actividades

    def medicamentos(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["medicamentos"], ordenar_por="nombre")

    def tomas_de_hoy(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["tomas"], desde=("tomadaEn", inicio_del_dia()))

    def _quien(self, quien: str | None) -> str:
        return quien or ("paciente" if self.app == "paciente" else "cuidador")

    def registrar_toma(self, pid: str, medicamento_id: str, hora: str, quien: str | None = None):
        fecha = dia_iso()
        self.db.guardar(f"{rutas_de(pid)['tomas']}/{id_toma(fecha, medicamento_id, hora)}", {
            "medicamentoId": medicamento_id, "fecha": fecha, "hora": hora, "tomadaEn": ahora_ms(),
            "marcadaPor": self._quien(quien),
        })

    def desmarcar_toma(self, pid: str, medicamento_id: str, hora: str):
        """Solo familiares y médicos: el paciente no puede desmarcar (evita que se tome una doble dosis)."""
        self.db.borrar(f"{rutas_de(pid)['tomas']}/{id_toma(dia_iso(), medicamento_id, hora)}")

    def hechos_de_hoy(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["hechos"], desde=("hechoEn", inicio_del_dia()))

    def marcar_hecho(self, pid: str, evento_id: str, quien: str | None = None):
        fecha = dia_iso()
        self.db.guardar(f"{rutas_de(pid)['hechos']}/{id_hecho(fecha, evento_id)}", {
            "eventoId": evento_id, "fecha": fecha, "hechoEn": ahora_ms(), "marcadoPor": self._quien(quien),
        })

    def desmarcar_hecho(self, pid: str, evento_id: str):
        self.db.borrar(f"{rutas_de(pid)['hechos']}/{id_hecho(dia_iso(), evento_id)}")

    # ------------------------------------------------------------------ alertas

    def _crear_alerta(self, pid: str, tipo: str, ubicacion: dict | None) -> str:
        return self.db.agregar(rutas_de(pid)["alertas"], {
            "tipo": tipo, "ts": ahora_ms(), "ubicacion": ubicacion, "atendida": False, "atendidaPor": None,
        })

    def alertas(self, pid: str, limite: int = 10) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["alertas"], ordenar_por="ts", descendente=True, limite=limite)

    def alertas_nuevas(self, pid: str, despues_de: int) -> list[dict]:
        """Solo las alertas creadas después de ese momento (ms). Casi siempre no hay ninguna."""
        return self.db.leer_coleccion(rutas_de(pid)["alertas"], desde=("ts", despues_de + 1), ordenar_por="ts")

    def pedir_ayuda(self, pid: str, paciente: dict, ubicacion: dict | None = None) -> str:
        """Botón de emergencia: guarda la alerta con la ubicación. Las apps del equipo la ven en su
        siguiente revisión (cada 10 segundos)."""
        return self._crear_alerta(pid, "emergencia", ubicacion or paciente.get("ubicacion"))

    def marcar_alerta_atendida(self, pid: str, alerta_id: str, quien: str):
        self.db.guardar(
            f"{rutas_de(pid)['alertas']}/{alerta_id}", {"atendida": True, "atendidaPor": quien}, combinar=True
        )

    # ----------------------------------------------- familia, agenda y bitácora

    def familiares(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["familiares"], ordenar_por="nombre")

    def familiar(self, pid: str, familiar_id: str) -> dict | None:
        return self.db.leer_doc(f"{rutas_de(pid)['familiares']}/{familiar_id}")

    def agenda(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["agenda"])

    def bitacora(self, pid: str) -> list[dict]:
        return self.db.leer_coleccion(rutas_de(pid)["bitacora"], ordenar_por="ts", descendente=True, limite=50)

    def agregar_nota(self, pid: str, texto: str, autor: str):
        self.db.agregar(rutas_de(pid)["bitacora"], {
            "texto": texto.strip(), "autor": autor, "autorUid": self.uid, "ts": ahora_ms(),
        })

    def _guardar_elemento(self, coleccion: str, datos: dict, elemento_id: str | None) -> str:
        datos = {k: v for k, v in datos.items() if k != "id"}
        if elemento_id:
            self.db.guardar(f"{coleccion}/{elemento_id}", datos)
            return elemento_id
        return self.db.agregar(coleccion, datos)

    def guardar_familiar(self, pid: str, datos: dict, familiar_id: str | None = None) -> str:
        return self._guardar_elemento(rutas_de(pid)["familiares"], datos, familiar_id)

    def guardar_medicamento(self, pid: str, datos: dict, medicamento_id: str | None = None) -> str:
        return self._guardar_elemento(rutas_de(pid)["medicamentos"], datos, medicamento_id)

    def guardar_evento(self, pid: str, datos: dict, evento_id: str | None = None) -> str:
        return self._guardar_elemento(rutas_de(pid)["agenda"], datos, evento_id)

    def borrar(self, pid: str, coleccion: str, elemento_id: str):
        """coleccion: 'familiares', 'medicamentos' o 'agenda'."""
        self.db.borrar(f"{rutas_de(pid)[coleccion]}/{elemento_id}")

    # ------------------------------------------------------------- la semana

    def semana(self, pid: str) -> dict:
        """Los datos de los últimos 7 días, para el reporte del médico (memoria/reporte.py)."""
        desde = inicio_del_dia(datetime.now() - timedelta(days=6))
        r = rutas_de(pid)
        return {
            "paciente": self.leer_paciente(pid),
            "medicamentos": self.medicamentos(pid),
            "agenda": self.agenda(pid),
            "tomas": self.db.leer_coleccion(r["tomas"], desde=("tomadaEn", desde)),
            "hechos": self.db.leer_coleccion(r["hechos"], desde=("hechoEn", desde)),
            "alertas": self.db.leer_coleccion(r["alertas"], desde=("ts", desde), ordenar_por="ts"),
            "bitacora": self.db.leer_coleccion(r["bitacora"], desde=("ts", desde), ordenar_por="ts"),
        }
