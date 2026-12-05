"""Prueba rápida del núcleo en modo demostración, sin abrir ventanas ni usar internet.

    python -m pruebas.prueba_nucleo

Usa una carpeta temporal, así no toca tus datos de demostración.
"""

import os
import tempfile
from datetime import datetime

os.environ["MEMORIA_DEMO"] = "1"
os.environ["FLET_APP_STORAGE_DATA"] = tempfile.mkdtemp(prefix="memoria-prueba-")

from memoria import avisos, qr  # noqa: E402
from memoria.api import Memoria  # noqa: E402
from memoria.fechas import actividades_del_dia, dosis_del_dia, hora_amigable, normalizar_hora  # noqa: E402
from memoria.reporte import resumen_semanal  # noqa: E402


def main():
    cuidador = Memoria("cuidador")
    paciente = Memoria("paciente")
    pid = paciente.paciente_id

    # Los dos ven al mismo paciente.
    assert cuidador.paciente_actual()["nombre"] == "María"
    assert cuidador.puede_editar(cuidador.paciente_actual())

    # Lo que guarda el cuidador lo ve el paciente.
    fid = cuidador.guardar_familiar(pid, {"nombre": "Lucía", "parentesco": "Nieta", "edad": 9, "telefono": "", "notas": "", "foto": None})
    assert paciente.familiar(pid, fid)["nombre"] == "Lucía"

    # Una toma confirmada por el paciente cambia el estado para el cuidador, y el cuidador puede desmarcarla.
    paciente.registrar_toma(pid, "vitamina-d", "14:00")
    estados = {(d["medicamento"]["id"], d["hora"]): d["estado"]
               for d in dosis_del_dia(cuidador.medicamentos(pid), cuidador.tomas_de_hoy(pid))}
    assert estados[("vitamina-d", "14:00")] == "tomada"
    cuidador.desmarcar_toma(pid, "vitamina-d", "14:00")
    assert not any(t["medicamentoId"] == "vitamina-d" for t in cuidador.tomas_de_hoy(pid))

    # Actividades de la agenda: marcar y desmarcar.
    paciente.marcar_hecho(pid, "cena")
    cena = next(a for a in actividades_del_dia(cuidador.agenda(pid), cuidador.hechos_de_hoy(pid)) if a["evento"]["id"] == "cena")
    assert cena["estado"] == "hecha" and cena["hecho"]["marcadoPor"] == "paciente"
    cuidador.desmarcar_hecho(pid, "cena")
    assert all(h["eventoId"] != "cena" for h in cuidador.hechos_de_hoy(pid))
    a_las_dos = datetime.now().replace(hour=14, minute=10)
    estados = {a["evento"]["id"]: a["estado"] for a in actividades_del_dia(cuidador.agenda(pid), [], a_las_dos)}
    assert estados["comida"] == "ahora" and estados["cena"] == "pendiente" and estados["caminata"] == "paso"

    # El botón de emergencia crea una alerta que el cuidador ve sin atender.
    alerta_id = paciente.pedir_ayuda(pid, paciente.leer_paciente(pid))
    assert any(a["id"] == alerta_id and not a["atendida"] for a in cuidador.alertas(pid))

    # Zona segura y batería: avisa al salir (una vez) y con 15% y 5% de batería.
    casa = cuidador.leer_paciente(pid)["zonaSegura"]
    assert paciente.reportar_ubicacion(pid, casa["lat"], casa["lng"], 10, 0.9) == []
    assert paciente.reportar_ubicacion(pid, casa["lat"] + 0.02, casa["lng"], 10, 0.9) == ["zona"]
    assert paciente.reportar_ubicacion(pid, casa["lat"] + 0.02, casa["lng"], 10, 0.14) == ["bateria"]
    assert paciente.reportar_ubicacion(pid, casa["lat"] + 0.02, casa["lng"], 10, 0.10) == []
    assert paciente.reportar_ubicacion(pid, casa["lat"], casa["lng"], 10, 0.04) == ["bateria_critica"]
    assert avisos.revisar_bateria(0.30, "critica") == (None, None)

    # Equipo: un familiar quita al vecino; nadie deja al paciente sin familiares.
    cuidador.quitar_del_equipo(pid, "don-luis")
    assert "don-luis" not in cuidador.leer_paciente(pid)["cuidadores"]
    try:
        cuidador.dejar_de_cuidar(pid)
        raise AssertionError("La única familiar no debería poder salirse")
    except Exception as error:
        assert "al menos un familiar" in str(error)

    # Reporte de la semana, fechas, horas y QR.
    resumen = resumen_semanal(cuidador.semana(pid))
    assert len(resumen["dias"]) == 7
    assert hora_amigable("14:30") == "2:30 de la tarde"
    assert normalizar_hora("8:00") == "08:00" and normalizar_hora("25:00") is None
    assert qr.leer_qr(qr.qr_de_familiar("abc")) == ("familiar", "abc")
    assert "llama a Ana: 4771234567" in qr.texto_identificacion(cuidador.leer_paciente(pid))

    print("✔ Todas las pruebas del núcleo pasaron")


if __name__ == "__main__":
    main()
