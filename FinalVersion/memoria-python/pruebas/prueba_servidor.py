"""Prueba del servidor (la base de datos en Python) y de sus reglas de seguridad.

    python -m pruebas.prueba_servidor

Arranca el servidor en esta computadora con una base de datos temporal, crea cuentas de prueba y
revisa lo que cada quien puede y no puede hacer. No toca tus datos ni manda correos.
"""

import importlib
import os
import tempfile
import threading
from pathlib import Path

from werkzeug.serving import make_server

from servidor.app import crear_app

CARPETA = Path(tempfile.mkdtemp(prefix="memoria-servidor-"))
CODIGOS: dict[str, str] = {}  # los correos de recuperación caen aquí en lugar de Gmail


def debe_fallar(funcion, *argumentos, contiene: str):
    try:
        funcion(*argumentos)
    except Exception as error:
        assert contiene in str(error), f"Se esperaba «{contiene}» y llegó «{error}»"
        return
    raise AssertionError(f"{funcion.__name__} debió fallar ({contiene})")


def main():
    app = crear_app({"base_de_datos": str(CARPETA / "prueba.db"), "gmail": {}},
                    enviar_codigo=lambda destino, codigo: CODIGOS.__setitem__(destino, codigo))
    servidor = make_server("127.0.0.1", 0, app)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()

    # El núcleo lee la dirección del servidor al importarse: primero se ajusta y después se importa.
    os.environ["MEMORIA_SERVIDOR"] = f"http://127.0.0.1:{servidor.server_port}"
    os.environ.pop("MEMORIA_DEMO", None)
    Memoria = importlib.import_module("memoria.api").Memoria
    resumen_semanal = importlib.import_module("memoria.reporte").resumen_semanal

    def cuenta(nombre: str, correo: str) -> "Memoria":
        m = Memoria("cuidador", CARPETA / nombre)
        m.registrar_cuidador(nombre, "4770000000", correo, "secreto1", True)
        return m

    # Cuentas y aviso de privacidad.
    debe_fallar(Memoria("cuidador", CARPETA / "x").registrar_cuidador, "X", "", "x@ejemplo.com", "secreto1", False,
                contiene="aviso de privacidad")
    ana = cuenta("Ana", "ana@ejemplo.com")
    assert not ana.aviso_pendiente(ana.perfil())
    debe_fallar(cuenta, "Otra", "ana@ejemplo.com", contiene="Ya existe")

    pid = ana.crear_paciente("María", "4779876543")
    med = ana.guardar_medicamento(pid, {"nombre": "Donepezilo", "dosis": "1 tableta", "horarios": ["08:00"], "activo": True, "foto": None})
    comida = ana.guardar_evento(pid, {"titulo": "Comida", "hora": "14:00", "repetir": "diario", "fecha": None, "icono": "comida", "notas": ""})

    # El celular del paciente se vincula con un código.
    cel = Memoria("paciente", CARPETA / "celular")
    debe_fallar(cel.vincular_dispositivo, "ZZZZZZ", contiene="no es válido")
    assert cel.vincular_dispositivo(ana.crear_codigo(pid, "María", "dispositivo")) == pid
    assert cel.leer_paciente(pid)["nombre"] == "María"

    # Zona segura y batería: las alertas llevan la ubicación.
    ana.guardar_zona_segura(pid, 21.1221, -101.6823, 300)
    assert cel.reportar_ubicacion(pid, 21.1222, -101.6824, 10, 0.80) == []
    assert cel.reportar_ubicacion(pid, 21.1400, -101.6823, 10, 0.80) == ["zona"]
    assert cel.reportar_ubicacion(pid, 21.1401, -101.6823, 10, 0.12) == ["bateria"]
    assert cel.reportar_ubicacion(pid, 21.1401, -101.6823, 10, 0.04) == ["bateria_critica"]
    alertas = ana.alertas(pid)
    assert {a["tipo"] for a in alertas} == {"zona", "bateria", "bateria_critica"} and all(a["ubicacion"] for a in alertas)
    assert cel.pedir_ayuda(pid, cel.leer_paciente(pid))

    # Lo que el celular del paciente NO puede hacer.
    assert cel.alertas(pid) == []  # las consultas solo devuelven lo que esa cuenta puede ver
    debe_fallar(cel.actualizar_paciente, pid, {"nombre": "Otra"}, contiene="permiso")
    debe_fallar(cel.guardar_medicamento, pid, {"nombre": "X", "horarios": []}, contiene="permiso")

    # Marcar y desmarcar: el paciente marca; solo familiares y médicos desmarcan.
    cel.registrar_toma(pid, med, "08:00")
    cel.marcar_hecho(pid, comida)
    assert len(ana.tomas_de_hoy(pid)) == 1 and ana.hechos_de_hoy(pid)[0]["marcadoPor"] == "paciente"
    debe_fallar(cel.desmarcar_toma, pid, med, "08:00", contiene="permiso")
    debe_fallar(cel.desmarcar_hecho, pid, comida, contiene="permiso")
    ana.desmarcar_toma(pid, med, "08:00")
    ana.desmarcar_hecho(pid, comida)
    assert not ana.tomas_de_hoy(pid) and not ana.hechos_de_hoy(pid)

    # Un vecino invitado ve, pero no cambia nada ni puede quitar a nadie.
    luis = cuenta("Luis", "luis@ejemplo.com")
    luis.unirse_como_cuidador(ana.crear_codigo(pid, "María", "cuidador", "vecino"))
    assert luis.leer_paciente(pid)["roles"][luis.uid] == "vecino"
    debe_fallar(luis.guardar_medicamento, pid, {"nombre": "X", "horarios": []}, contiene="permiso")
    debe_fallar(luis.quitar_del_equipo, pid, ana.uid, contiene="Solo un familiar")
    # Aunque se salte las revisiones de la app, el servidor lo rechaza.
    debe_fallar(luis.db.quitar_de_lista, f"pacientes/{pid}", "cuidadores", ana.uid, [f"roles.{ana.uid}"], contiene="permiso")
    debe_fallar(luis.db.guardar, f"pacientes/{pid}", {"roles": {ana.uid: "familiar", luis.uid: "familiar"}}, True, contiene="permiso")

    # La única familiar no puede salirse; sí puede quitar al vecino.
    debe_fallar(ana.dejar_de_cuidar, pid, contiene="al menos un familiar")
    debe_fallar(ana.db.quitar_de_lista, f"pacientes/{pid}", "cuidadores", ana.uid, [f"roles.{ana.uid}"], contiene="permiso")
    ana.quitar_del_equipo(pid, luis.uid)
    debe_fallar(luis.leer_paciente, pid, contiene="permiso")
    assert luis.mis_pacientes() == [] and all(m["id"] != luis.uid for m in ana.equipo(pid))

    # Con otro familiar en el equipo, Ana ya puede dejar de cuidar.
    beto = cuenta("Beto", "beto@ejemplo.com")
    beto.unirse_como_cuidador(ana.crear_codigo(pid, "María", "cuidador", "familiar"))
    ana.dejar_de_cuidar(pid)
    assert ana.mis_pacientes() == [] and [p["id"] for p in beto.mis_pacientes()] == [pid]

    # Desvincular el celular.
    beto.desvincular_celular(pid)
    debe_fallar(cel.leer_paciente, pid, contiene="permiso")

    # Recuperar la contraseña con el código del correo.
    ana.recuperar_contrasena("ana@ejemplo.com")
    codigo = CODIGOS["ana@ejemplo.com"]
    debe_fallar(ana.restablecer_contrasena, "ana@ejemplo.com", "111111" if codigo != "111111" else "222222", "nueva123",
                contiene="no es correcto")
    ana.restablecer_contrasena("ana@ejemplo.com", codigo, "nueva123")
    otra = Memoria("cuidador", CARPETA / "ana2")
    debe_fallar(otra.iniciar_sesion, "ana@ejemplo.com", "secreto1", contiene="incorrectos")
    otra.iniciar_sesion("ana@ejemplo.com", "nueva123")

    # El reporte de la semana se arma con los datos del servidor.
    assert len(resumen_semanal(beto.semana(pid))["dias"]) == 7

    servidor.shutdown()
    print("✔ El servidor y sus reglas de seguridad funcionan")


if __name__ == "__main__":
    main()
