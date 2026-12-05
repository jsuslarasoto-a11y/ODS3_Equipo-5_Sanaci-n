"""Reporte semanal para el médico: pastillas tomadas, actividades hechas, alertas y notas del equipo.

`resumen_semanal()` hace las cuentas (sin dibujar nada) y `reporte_pdf()` arma el PDF con reportlab.
Lo usa la app del cuidador para computadora.
"""

from datetime import datetime, timedelta
from xml.sax.saxutils import escape

from .fechas import a_minutos, desde_ms, dia_iso, eventos_del_dia, fecha_larga, hora_amigable, hora_de, id_hecho, id_toma
from .modelos import texto_alerta


def resumen_semanal(datos: dict, hoy: datetime | None = None) -> dict:
    """Día por día, los últimos 7 días: qué pastillas y actividades tocaban y cuáles se marcaron.

    `datos` es lo que devuelve Memoria.semana(). Las dosis esperadas se calculan con los horarios
    actuales de cada medicina.
    """
    hoy = hoy or datetime.now()
    minutos_ahora = hoy.hour * 60 + hoy.minute
    tomas = {t["id"] for t in datos["tomas"]}
    hechos = {h["id"] for h in datos["hechos"]}
    medicamentos = [m for m in datos["medicamentos"] if m.get("activo", True)]
    dias = []
    for atras in range(6, -1, -1):
        fecha = hoy - timedelta(days=atras)
        dia = dia_iso(fecha)
        # Hoy solo cuenta lo que ya debió pasar.
        ya_paso = (lambda hora: True) if atras else (lambda hora: a_minutos(hora) <= minutos_ahora)
        dosis = [(m, h) for m in medicamentos for h in m.get("horarios", []) if ya_paso(h)]
        actividades = [e for e in eventos_del_dia(datos["agenda"], fecha) if ya_paso(e["hora"])]
        dias.append({
            "fecha": fecha,
            "dosis": [(m["nombre"], h, id_toma(dia, m["id"], h) in tomas) for m, h in dosis],
            "actividades": [(e["titulo"], e["hora"], id_hecho(dia, e["id"]) in hechos) for e in actividades],
            "alertas": [a for a in datos["alertas"] if dia_iso(desde_ms(a["ts"])) == dia],
        })
    return {"dias": dias, "medicamentos": medicamentos}


def _porcentaje(lista: list[tuple]) -> str:
    if not lista:
        return "—"
    hechas = sum(1 for x in lista if x[-1])
    return f"{hechas} de {len(lista)} ({round(hechas * 100 / len(lista))}%)"


def reporte_pdf(datos: dict, ruta: str):
    """Escribe el reporte en `ruta` (un archivo .pdf)."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    resumen = resumen_semanal(datos)
    paciente = datos["paciente"]
    estilos = getSampleStyleSheet()
    azul = colors.HexColor("#1F5FBF")
    estilo_tabla = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), azul), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDE3E8")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
    ])
    inicio, fin = resumen["dias"][0]["fecha"], resumen["dias"][-1]["fecha"]
    historia = [
        Paragraph(f"Reporte semanal de {escape(paciente['nombre'])}", estilos["Title"]),
        Paragraph(f"Del {fecha_larga(inicio).lower()} al {fecha_larga(fin).lower()} de {fin.year}. "
                  f"Generado con Memoria Cuidador el {fecha_larga().lower()} a las {hora_amigable(hora_de())}.",
                  estilos["Normal"]),
        Spacer(1, 12),
        Paragraph("Resumen por día", estilos["Heading2"]),
    ]
    filas = [["Día", "Pastillas tomadas", "Actividades hechas", "Alertas"]]
    for d in resumen["dias"]:
        filas.append([fecha_larga(d["fecha"]), _porcentaje(d["dosis"]), _porcentaje(d["actividades"]),
                      str(len(d["alertas"])) if d["alertas"] else "—"])
    tabla = Table(filas, colWidths=[150, 120, 120, 60])
    tabla.setStyle(estilo_tabla)
    historia += [tabla, Spacer(1, 12)]

    if resumen["medicamentos"]:
        historia.append(Paragraph("Pastillas día por día", estilos["Heading2"]))
        encabezado = ["Medicina y hora"] + [d["fecha"].strftime("%d/%m") for d in resumen["dias"]]
        filas = [encabezado]
        for m in resumen["medicamentos"]:
            for h in m.get("horarios", []):
                fila = [f"{m['nombre']} · {hora_amigable(h)}"]
                for d in resumen["dias"]:
                    marca = next((tomada for nombre, hora, tomada in d["dosis"] if nombre == m["nombre"] and hora == h), None)
                    fila.append("—" if marca is None else "Sí" if marca else "No")
                filas.append(fila)
        tabla = Table(filas, colWidths=[170] + [44] * 7)
        tabla.setStyle(estilo_tabla)
        historia += [tabla, Paragraph("Sí: alguien la marcó como tomada. No: pasó la hora sin marcarla. "
                                      "—: todavía no era hora.", estilos["Italic"]), Spacer(1, 12)]

    alertas = [a for d in resumen["dias"] for a in d["alertas"]]
    historia.append(Paragraph("Alertas de la semana", estilos["Heading2"]))
    if alertas:
        for a in alertas:
            cuando = desde_ms(a["ts"])
            texto = texto_alerta(a, paciente["nombre"]).split(" ", 1)[1]  # sin el emoji
            atendida = f" Atendida por {a['atendidaPor']}." if a.get("atendidaPor") else ""
            historia.append(Paragraph(escape(f"{fecha_larga(cuando)}, {hora_amigable(hora_de(cuando))}: {texto}.{atendida}"),
                                      estilos["Normal"]))
    else:
        historia.append(Paragraph("No hubo alertas.", estilos["Normal"]))

    historia += [Spacer(1, 12), Paragraph("Notas del equipo", estilos["Heading2"])]
    for nota in datos["bitacora"] or []:
        cuando = desde_ms(nota["ts"])
        historia.append(Paragraph(f"<b>{escape(nota['autor'])}</b>, {fecha_larga(cuando)}: {escape(nota['texto'])}",
                                  estilos["Normal"]))
    if not datos["bitacora"]:
        historia.append(Paragraph("No hay notas esta semana.", estilos["Normal"]))

    historia += [Spacer(1, 16), Paragraph(
        "Las pastillas y actividades las marca la persona o su equipo en la app: este reporte muestra lo que se "
        "marcó, no comprueba que se hayan tomado. Las dosis esperadas usan los horarios actuales.", estilos["Italic"])]
    SimpleDocTemplate(ruta, pagesize=letter, title=f"Reporte semanal de {paciente['nombre']}",
                      leftMargin=48, rightMargin=48, topMargin=48, bottomMargin=48).build(historia)
