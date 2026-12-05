"""Datos de ejemplo del modo demostración: María, su familia, sus medicinas y su día."""

import math

from .fechas import ahora_ms, dia_iso, id_hecho, id_toma, inicio_del_dia
from .privacidad import VERSION_AVISO

ID_PACIENTE_DEMO = "demo"
UID_CUIDADOR_DEMO = "demo-cuidador"
UID_DISPOSITIVO_DEMO = "demo-dispositivo"

# Centro de León, Guanajuato.
CASA = {"lat": 21.1221, "lng": -101.6823}


def sembrar_demo() -> dict:
    """Devuelve {ruta: datos} con todos los documentos de ejemplo."""
    ahora = ahora_ms()
    hoy = dia_iso()
    base = f"pacientes/{ID_PACIENTE_DEMO}"
    minutos = 60_000
    docs: dict = {}

    # Un paseo de ida y vuelta durante las últimas tres horas.
    for i in range(13):
        avance = math.sin(i / 12 * math.pi)
        docs[f"{base}/recorrido/p{i}"] = {
            "lat": CASA["lat"] + avance * 0.004,
            "lng": CASA["lng"] + avance * 0.003 + (0.0008 if i > 6 else 0),
            "ts": ahora - (180 - i * 14) * minutos,
        }
    ultimo = docs[f"{base}/recorrido/p12"]

    aceptado = {"version": VERSION_AVISO, "fecha": ahora}
    docs[f"cuidadores/{UID_CUIDADOR_DEMO}"] = {"nombre": "Ana López", "telefono": "4771234567", "avisoAceptado": aceptado}
    docs[base] = {
        "nombre": "María",
        "foto": None,
        "telefono": "4779876543",
        "contactoPrincipal": {"nombre": "Ana", "telefono": "4771234567"},
        "numeroEmergencia": "911",
        "cuidadores": [UID_CUIDADOR_DEMO, "dr-ramirez", "don-luis"],
        "roles": {UID_CUIDADOR_DEMO: "familiar", "dr-ramirez": "medico", "don-luis": "vecino"},
        "dispositivoUid": UID_DISPOSITIVO_DEMO,
        "ubicacion": {"lat": ultimo["lat"], "lng": ultimo["lng"], "precision": 15, "ts": ultimo["ts"]},
        "bateria": 0.64,
        "zonaSegura": {"lat": CASA["lat"], "lng": CASA["lng"], "radio": 600, "activa": True},
        "domicilio": {"direccion": "Calle Madero 120, Zona Centro, León, Gto.", "foto": None},
        "fueraDeZona": False,
        "avisoBateria": None,
        "consentimiento": {"por": UID_CUIDADOR_DEMO, "fecha": ahora, "version": VERSION_AVISO},
        "creado": ahora,
    }

    docs[f"{base}/equipo/{UID_CUIDADOR_DEMO}"] = {"nombre": "Ana López", "telefono": "4771234567", "rol": "familiar"}
    docs[f"{base}/equipo/dr-ramirez"] = {"nombre": "Dr. Ramírez", "telefono": "4770001111", "rol": "medico"}
    docs[f"{base}/equipo/don-luis"] = {"nombre": "Don Luis (vecino)", "telefono": "4770002222", "rol": "vecino"}

    familia = [
        ("ana", "Ana", "Hija", 45, "4771234567", "Vive cerca y te visita los domingos. Le encanta cocinar contigo."),
        ("carlos", "Carlos", "Nieto", 17, "", "Es hijo de Ana. Estudia la preparatoria y juega fútbol."),
        ("roberto", "Roberto", "Hermano", 72, "4770003333", "Tu hermano menor. Le gusta platicar de cuando eran niños."),
    ]
    for fid, nombre, parentesco, edad, telefono, notas in familia:
        docs[f"{base}/familiares/{fid}"] = {
            "nombre": nombre, "parentesco": parentesco, "edad": edad,
            "telefono": telefono, "notas": notas, "foto": None,
        }

    medicinas = [
        ("donepezilo", "Donepezilo", "1 tableta de 10 mg", ["08:00"], "Con el desayuno."),
        ("memantina", "Memantina", "1 tableta de 10 mg", ["08:00", "20:00"], ""),
        ("vitamina-d", "Vitamina D", "1 cápsula", ["14:00"], "Con la comida."),
    ]
    for mid, nombre, dosis, horarios, indicaciones in medicinas:
        docs[f"{base}/medicamentos/{mid}"] = {
            "nombre": nombre, "dosis": dosis, "horarios": horarios,
            "indicaciones": indicaciones, "foto": None, "activo": True,
        }

    # Las pastillas de la mañana ya se tomaron (si ya pasó la mañana).
    ocho_y_cinco = inicio_del_dia() + (8 * 60 + 5) * minutos
    if ahora > ocho_y_cinco:
        for mid in ("donepezilo", "memantina"):
            docs[f"{base}/tomas/{id_toma(hoy, mid, '08:00')}"] = {
                "medicamentoId": mid, "fecha": hoy, "hora": "08:00", "tomadaEn": ocho_y_cinco,
            }

    agenda = [
        ("desayuno", "Desayuno", "08:30", "comida", None),
        ("caminata", "Caminata por el parque", "10:00", "paseo", None),
        ("comida", "Comida", "14:00", "comida", None),
        ("visita", "Visita de Ana", "17:00", "visita", hoy),
        ("cena", "Cena", "19:30", "comida", None),
        ("dormir", "Hora de dormir", "21:30", "dormir", None),
    ]
    for eid, titulo, hora, icono, fecha in agenda:
        docs[f"{base}/agenda/{eid}"] = {
            "titulo": titulo, "hora": hora, "icono": icono, "notas": "",
            "repetir": "unaVez" if fecha else "diario", "fecha": fecha,
        }

    # El desayuno ya se marcó como hecho (si ya pasó).
    nueve = inicio_del_dia() + 9 * 60 * minutos
    if ahora > nueve:
        docs[f"{base}/hechos/{id_hecho(hoy, 'desayuno')}"] = {
            "eventoId": "desayuno", "fecha": hoy, "hechoEn": nueve, "marcadoPor": "paciente",
        }

    docs[f"{base}/bitacora/n1"] = {
        "texto": "Durmió bien y desayunó completo. Preguntó por Roberto.",
        "autor": "Ana López",
        "autorUid": UID_CUIDADOR_DEMO,
        "ts": inicio_del_dia() + 9 * 60 * minutos,
    }
    return docs
