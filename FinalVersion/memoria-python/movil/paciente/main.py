"""App del paciente para celular (Flet): botones enormes, letra grande y ubicación.

Desde la carpeta memoria-python:
    flet run movil/paciente/main.py            -> en una ventana de la computadora
    flet run --web movil/paciente/main.py      -> en el navegador
    flet run --android movil/paciente/main.py  -> en el celular, con la app "Flet" (misma red Wi-Fi)
"""

import asyncio
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # para encontrar comun.py

import flet as ft  # noqa: E402
import flet_geolocator as ftg  # noqa: E402

from comun import aviso, avatar, en_hilo  # noqa: E402
from memoria.api import Memoria  # noqa: E402
from memoria.avisos import distancia_a_casa, distancia_en_palabras  # noqa: E402
from memoria.config import BATERIA_BAJA, BATERIA_CRITICA, BATERIA_RECUPERADA, MODO_DEMO, NUMERO_EMERGENCIA  # noqa: E402
from memoria.fechas import (  # noqa: E402
    a_minutos,
    actividades_del_dia,
    desde_ms,
    dia_iso,
    dosis_del_dia,
    fecha_larga,
    hora_amigable,
    hora_de,
    momento_del_dia,
)
from memoria.geo import url_como_llegar, url_ver_en_mapa, url_whatsapp  # noqa: E402
from memoria.modelos import ICONOS_EVENTO  # noqa: E402
from memoria.privacidad import aviso_completo, resumen_paciente  # noqa: E402

C = {
    "fondo": "#FFF8EE",
    "tarjeta": "#FFFFFF",
    "borde": "#E8DCC8",
    "texto": "#1B1B1B",
    "suave": "#4A4A4A",
    "familia": "#1F5FBF",
    "pastillas": "#6A3FA0",
    "dia": "#B04F00",
    "llamar": "#1E7B34",
    "donde": "#00796B",
    "sos": "#C62828",
}
MINUTOS_ENTRE_UBICACIONES = 2
SEGUNDOS_ENTRE_REVISIONES_DE_BATERIA = 30


def describir(familiar: dict) -> str:
    partes = [f"Se llama {familiar['nombre']}."]
    if familiar.get("parentesco"):
        partes.append(f"Es tu {familiar['parentesco'].lower()}.")
    if familiar.get("edad"):
        partes.append(f"Tiene {familiar['edad']} años.")
    return " ".join(partes)


async def main(page: ft.Page):
    page.title = "Memoria"
    page.bgcolor = C["fondo"]
    page.theme = ft.Theme(color_scheme_seed=C["familia"])
    page.theme_mode = ft.ThemeMode.LIGHT  # siempre claro, aunque el celular esté en modo oscuro

    memoria = Memoria("paciente")
    lanzador = ft.UrlLauncher()
    vibrador = ft.HapticFeedback()
    bateria = ft.Battery()
    geo = ftg.Geolocator(configuration=ftg.GeolocatorConfiguration(accuracy=ftg.GeolocatorPositionAccuracy.HIGH))
    estado: dict = {"paciente": None, "avisados": set()}

    # ------------------------------------------------------------ piezas

    def texto(valor, tamano=22, negrita=False, color=None, centrado=False) -> ft.Text:
        return ft.Text(
            valor, size=tamano, weight=ft.FontWeight.BOLD if negrita else ft.FontWeight.NORMAL,
            color=color or C["texto"], text_align=ft.TextAlign.CENTER if centrado else ft.TextAlign.START,
        )

    def tarjeta(*controles, borde=None, **opciones) -> ft.Container:
        return ft.Container(
            content=ft.Column(list(controles), spacing=8, **opciones.pop("columna", {})),
            bgcolor=C["tarjeta"], padding=18, border_radius=ft.BorderRadius.all(22),
            border=ft.Border.all(4 if borde else 2, borde or C["borde"]), **opciones,
        )

    def boton_ancho(etiqueta, color, al_tocar, contorno=False) -> ft.Container:
        return ft.Container(
            content=texto(etiqueta, 24, True, color if contorno else "white", centrado=True),
            bgcolor=C["tarjeta"] if contorno else color, border=ft.Border.all(3, color) if contorno else None,
            border_radius=ft.BorderRadius.all(20), padding=18, alignment=ft.Alignment.CENTER,
            on_click=al_tocar, ink=True,
        )

    def boton_grande(emoji, etiqueta, color, al_tocar) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                [texto(emoji, 46, centrado=True), texto(etiqueta, 24, True, "white", centrado=True)],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=4,
            ),
            bgcolor=color, border_radius=ft.BorderRadius.all(24), padding=14, height=170, expand=True,
            alignment=ft.Alignment.CENTER, on_click=al_tocar, ink=True,
        )

    def vista(ruta: str, controles: list, volver=True) -> ft.View:
        arriba = []
        if volver:
            arriba.append(ft.Container(
                content=texto("←  Volver", 22, True), bgcolor=C["tarjeta"], padding=ft.Padding.symmetric(vertical=10, horizontal=18),
                border=ft.Border.all(2, C["borde"]), border_radius=ft.BorderRadius.all(16),
                on_click=lambda e: page.navigate("/"), ink=True,
            ))
        return ft.View(route=ruta, bgcolor=C["fondo"], padding=16, scroll=ft.ScrollMode.AUTO, spacing=14,
                       controls=arriba + controles)

    async def llamar(telefono: str):
        numero = "".join(c for c in telefono if c.isdigit() or c == "+")
        try:
            await lanzador.launch_url(f"tel:{numero}")
        except Exception:
            aviso(page, f"Marca este número: {telefono}")

    async def abrir(url: str):
        try:
            await lanzador.launch_url(url)
        except Exception:
            aviso(page, "No se pudo abrir.", C["sos"])

    # ------------------------------------------------------------ pantallas

    def vista_vincular() -> ft.View:
        codigo = ft.TextField(
            text_size=36, text_align=ft.TextAlign.CENTER, max_length=6,
            capitalization=ft.TextCapitalization.CHARACTERS, hint_text="ABC234",
        )
        error = texto("", 20, True, C["sos"])

        async def vincular(_):
            error.value = "Vinculando…"
            error.update()
            try:
                await en_hilo(memoria.vincular_dispositivo, codigo.value or "")
            except Exception as problema:
                error.value = str(problema)
                error.update()
                return
            await mostrar_ruta()
            page.run_task(rastrear)

        codigo.on_submit = vincular
        return vista("/vincular", [
            texto("Bienvenido a Memoria", 32, True),
            tarjeta(
                texto("Este paso lo hace un familiar:", 20, True),
                texto("1. En Memoria Cuidador, entra a Más → Celular del paciente.", 18),
                texto("2. Escribe aquí las 6 letras del código.", 18),
            ),
            codigo, error, boton_ancho("Vincular", C["familia"], vincular),
            texto("Al vincular, el familiar acepta el aviso de privacidad en nombre de la persona.", 15, color=C["suave"]),
            ft.TextButton("Leer el aviso de privacidad", on_click=lambda e: page.navigate("/privacidad")),
        ], volver=False)

    async def vista_inicio() -> ft.View:
        p = estado["paciente"]
        pid = memoria.paciente_id
        ahora = datetime.now()
        saludo, emoji = momento_del_dia(ahora)
        medicamentos, tomas = await asyncio.gather(
            en_hilo(memoria.medicamentos, pid), en_hilo(memoria.tomas_de_hoy, pid)
        )
        pendientes = sum(1 for d in dosis_del_dia(medicamentos, tomas) if d["estado"] in ("toca", "olvidada"))

        cabecera = tarjeta(
            texto(f"{emoji}  {saludo}, {p['nombre']}", 22, color=C["suave"]),
            texto(fecha_larga(ahora), 30, True),
            texto(hora_amigable(hora_de(ahora)), 26, True),
        )
        # Mantener presionada la fecha abre los ajustes (pensados para el cuidador).
        cabecera.on_long_press = lambda e: page.navigate("/ajustes")

        contacto = p.get("contactoPrincipal") or {}
        cuarto = (
            boton_grande("☎️", f"Llamar a {contacto['nombre']}", C["llamar"], lambda e: page.run_task(llamar, contacto["telefono"]))
            if contacto.get("telefono") else
            boton_grande("👥", "¿Quién es?", C["llamar"], lambda e: page.navigate("/familia"))
        )
        sos = ft.Container(
            content=ft.Column([texto("🚨  Necesito ayuda", 30, True, "white"), texto("Mantén presionado", 18, True, "#FFE3E3")], spacing=2),
            bgcolor=C["sos"], border_radius=ft.BorderRadius.all(26), padding=22, ink=True,
            border=ft.Border.all(4, "#8E1B1B"),
            # Un toque no hace nada: hay que mantenerlo presionado, para no avisar sin querer.
            on_click=lambda e: aviso(page, "Mantén presionado el botón para pedir ayuda", C["sos"]),
            on_long_press=lambda e: page.navigate("/ayuda"),
        )
        controles = [
            cabecera,
            ft.Row([
                boton_grande("👪", "Mi familia", C["familia"], lambda e: page.navigate("/familia")),
                boton_grande("💊", f"Mis pastillas{f' ({pendientes})' if pendientes else ''}", C["pastillas"],
                             lambda e: page.navigate("/pastillas")),
            ], spacing=12),
            ft.Row([boton_grande("📅", "Mi día", C["dia"], lambda e: page.navigate("/dia")), cuarto], spacing=12),
            boton_ancho("📍  ¿Dónde estoy?", C["donde"], lambda e: page.navigate("/donde")),
            sos,
        ]
        if MODO_DEMO:
            controles.insert(0, ft.Container(
                content=ft.Text("Modo demostración: datos de ejemplo.", size=12, color="#5B4300"),
                bgcolor="#FFF4C2", padding=8, border_radius=ft.BorderRadius.all(8),
            ))
        return vista("/", controles, volver=False)

    async def vista_familia() -> ft.View:
        familiares = await en_hilo(memoria.familiares, memoria.paciente_id)
        tarjetas = [
            ft.Container(
                content=ft.Column([
                    avatar(f["nombre"], f.get("foto"), 130, cuadrado=True),
                    texto(f["nombre"], 24, True, centrado=True),
                    texto(f.get("parentesco", ""), 18, color=C["suave"], centrado=True),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                bgcolor=C["tarjeta"], padding=12, border_radius=ft.BorderRadius.all(22),
                border=ft.Border.all(2, C["borde"]), on_click=lambda e, fid=f["id"]: page.navigate(f"/familia/{fid}"),
                ink=True, col={"xs": 6},
            )
            for f in familiares
        ]
        contenido = ft.ResponsiveRow(tarjetas, spacing=12, run_spacing=12) if tarjetas else texto(
            "Tu familia todavía no ha agregado fotos.", 22, color=C["suave"])
        return vista("/familia", [texto("Mi familia", 34, True), contenido])

    async def vista_ficha(familiar_id: str) -> ft.View:
        familiar = await en_hilo(memoria.familiar, memoria.paciente_id, familiar_id)
        if not familiar:
            return vista(f"/familia/{familiar_id}", [texto("No encontré a esta persona.", 26, True)])
        controles = [
            ft.Container(avatar(familiar["nombre"], familiar.get("foto"), 240, cuadrado=True), alignment=ft.Alignment.CENTER),
            texto("Se llama", 20, color=C["suave"], centrado=True),
            texto(familiar["nombre"], 46, True, centrado=True),
        ]
        if familiar.get("parentesco"):
            controles.append(texto(f"Es tu {familiar['parentesco'].lower()}", 30, True, C["familia"], centrado=True))
        if familiar.get("edad"):
            controles.append(texto(f"Tiene {familiar['edad']} años", 24, centrado=True))
        if familiar.get("notas"):
            controles.append(tarjeta(texto(familiar["notas"], 22)))
        if familiar.get("telefono"):
            controles.append(boton_ancho(f"☎️  Llamar a {familiar['nombre']}", C["llamar"],
                                         lambda e: page.run_task(llamar, familiar["telefono"])))
        return vista(f"/familia/{familiar_id}", [ft.Column(controles, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER)])

    async def vista_pastillas() -> ft.View:
        pid = memoria.paciente_id
        medicamentos, tomas = await asyncio.gather(en_hilo(memoria.medicamentos, pid), en_hilo(memoria.tomas_de_hoy, pid))
        dosis = dosis_del_dia(medicamentos, tomas)

        async def tomar(d):
            await en_hilo(memoria.registrar_toma, pid, d["medicamento"]["id"], d["hora"])
            await vibrador.medium_impact()
            aviso(page, "Muy bien. Ya quedó anotado.", C["llamar"])
            await mostrar_ruta()

        controles = [texto("Mis pastillas", 34, True)]
        if not any(d["estado"] in ("toca", "olvidada") for d in dosis):
            controles.append(tarjeta(texto("✔ No tienes pastillas pendientes ahora.", 22, True, C["llamar"]), borde=C["llamar"]))
        for d in dosis:
            med = d["medicamento"]
            filas = [texto(f"💊 {med['nombre']}", 26, True), texto(f"{med['dosis']} · {hora_amigable(d['hora'])}", 20, color=C["suave"])]
            if med.get("indicaciones"):
                filas.append(texto(med["indicaciones"], 18, color=C["suave"]))
            if d["estado"] == "tomada":
                filas.append(texto(f"✔ Ya la tomaste ({hora_amigable(hora_de(desde_ms(d['toma']['tomadaEn'])))})", 20, True, C["llamar"]))
            elif d["estado"] == "pendiente":
                filas.append(texto("Todavía no es hora", 20, True, C["suave"]))
            else:
                if d["estado"] == "olvidada":
                    filas.append(texto("Ya pasó la hora", 20, True, C["dia"]))
                filas.append(boton_ancho("✔  Ya me la tomé", C["llamar"], lambda e, d=d: page.run_task(tomar, d)))
            if med.get("foto"):  # la foto de la pastilla ayuda a reconocerla
                filas = [ft.Row([avatar(med["nombre"], med["foto"], 96, cuadrado=True),
                                 ft.Column(filas, spacing=6, expand=True)], vertical_alignment=ft.CrossAxisAlignment.START)]
            controles.append(tarjeta(*filas, borde=C["pastillas"] if d["estado"] in ("toca", "olvidada") else None))
        if not dosis:
            controles.append(texto("Tu familia todavía no ha anotado medicinas.", 20, color=C["suave"]))
        return vista("/pastillas", controles)

    async def vista_dia() -> ft.View:
        """La agenda de hoy. Cuando llega la hora de algo aparece «Ya lo hice»; desmarcar solo lo hace la familia."""
        pid = memoria.paciente_id
        agenda, hechos = await asyncio.gather(en_hilo(memoria.agenda, pid), en_hilo(memoria.hechos_de_hoy, pid))
        actividades = actividades_del_dia(agenda, hechos)
        siguiente = next((a for a in actividades if a["estado"] in ("ahora", "pendiente")), None)

        async def hecho(actividad):
            await en_hilo(memoria.marcar_hecho, pid, actividad["evento"]["id"])
            await vibrador.medium_impact()
            aviso(page, "Muy bien. Ya quedó anotado.", C["llamar"])
            await mostrar_ruta()

        controles = [texto("Mi día", 34, True), texto(fecha_larga(), 24, True, C["suave"])]
        for a in actividades:
            e, estado = a["evento"], a["estado"]
            es_siguiente = a is siguiente
            emoji = ICONOS_EVENTO.get(e.get("icono"), ("⭐", ""))[0]
            filas = [texto("LO QUE SIGUE", 16, True, C["dia"])] if es_siguiente else []
            filas += [
                texto(hora_amigable(e["hora"]), 20, True, C["suave"]),
                texto(f"{'✔' if estado == 'hecha' else emoji} {e['titulo']}", 26, True, C["suave"] if estado == "hecha" else C["texto"]),
            ]
            if e.get("notas"):
                filas.append(texto(e["notas"], 18, color=C["suave"]))
            if estado == "hecha":
                filas.append(texto(f"Ya lo hiciste ({hora_amigable(hora_de(desde_ms(a['hecho']['hechoEn'])))})", 18, True, C["llamar"]))
            elif estado in ("ahora", "paso"):
                filas.append(boton_ancho("✔  Ya lo hice", C["llamar"], lambda ev, a=a: page.run_task(hecho, a)))
            controles.append(tarjeta(*filas, borde=C["dia"] if es_siguiente else None))
        if not actividades:
            controles.append(texto("Hoy no hay actividades anotadas.", 22, color=C["suave"]))
        return vista("/dia", controles)

    async def vista_donde() -> ft.View:
        """¿Dónde estoy?: qué tan lejos está de su casa, la dirección y la foto, y a quién llamar."""
        p = estado["paciente"]
        casa = p.get("zonaSegura")
        domicilio = p.get("domicilio") or {}
        contacto = p.get("contactoPrincipal") or {}
        ubicacion = None
        try:
            posicion = await geo.get_current_position()
            ubicacion = {"lat": posicion.latitude, "lng": posicion.longitude}
        except Exception:
            pass  # sin GPS se muestra solo la dirección
        controles = [texto("¿Dónde estoy?", 34, True)]
        distancia = distancia_a_casa(p, ubicacion)
        if distancia is not None:
            en_casa = distancia <= casa["radio"]
            frase = "Estás en tu casa." if en_casa else f"Estás a {distancia_en_palabras(distancia)} de tu casa."
            controles.append(tarjeta(texto(frase, 30, True, C["llamar"] if en_casa else C["dia"]), borde=C["donde"]))
        if domicilio.get("foto"):
            controles.append(ft.Container(avatar("Casa", domicilio["foto"], 240, cuadrado=True), alignment=ft.Alignment.CENTER))
        if domicilio.get("direccion"):
            controles.append(tarjeta(texto("Tu casa está en:", 20, color=C["suave"]), texto(domicilio["direccion"], 26, True)))
        if casa and distancia is not None and distancia > casa["radio"]:
            controles.append(boton_ancho("🗺️  Cómo llegar a mi casa", C["donde"],
                                         lambda e: page.run_task(abrir, url_como_llegar(casa["lat"], casa["lng"], a_pie=True))))
        controles.append(texto("Si no sabes dónde estás, quédate tranquilo y llama a tu familia.", 20, color=C["suave"]))
        if contacto.get("telefono"):
            controles.append(boton_ancho(f"☎️  Llamar a {contacto['nombre']}", C["llamar"],
                                         lambda e: page.run_task(llamar, contacto["telefono"])))
        return vista("/donde", controles)

    def vista_privacidad() -> ft.View:
        controles = [texto("Aviso de privacidad", 32, True), tarjeta(*[texto(f"• {f}", 19) for f in resumen_paciente()])]
        for titulo, parrafo in aviso_completo():
            controles += [texto(titulo, 16, True, C["familia"]), texto(parrafo, 14, color=C["suave"])]
        return vista("/privacidad", controles)

    def vista_ayuda() -> ft.View:
        """Manda la alerta con su ubicación y, además, abre la llamada a su contacto principal."""
        p = estado["paciente"]
        mensaje = texto("Avisando a tu familia…", 30, True, centrado=True)
        contacto = p.get("contactoPrincipal") or {}
        lugar: dict = {"ubicacion": p.get("ubicacion")}

        async def enviar_alerta():
            await vibrador.heavy_impact()
            try:
                posicion = await geo.get_current_position()
                lugar["ubicacion"] = {"lat": posicion.latitude, "lng": posicion.longitude,
                                      "precision": posicion.accuracy, "ts": int(datetime.now().timestamp() * 1000)}
            except Exception:
                pass  # sin GPS se manda la última ubicación conocida
            try:
                await en_hilo(memoria.pedir_ayuda, memoria.paciente_id, p, lugar["ubicacion"])
                mensaje.value, mensaje.color = "✔ Tu familia ya sabe que necesitas ayuda", C["llamar"]
            except Exception:
                mensaje.value, mensaje.color = "No se pudo avisar por internet. Llama por teléfono.", C["sos"]
            mensaje.update()
            if contacto.get("telefono"):
                await asyncio.sleep(1.5)  # un momento para leer el mensaje, y se abre la llamada
                await llamar(contacto["telefono"])

        async def mandar_mensaje():
            texto_mensaje = f"Soy {p['nombre']}. Necesito ayuda."
            if lugar["ubicacion"]:
                texto_mensaje += f" Estoy aquí: {url_ver_en_mapa(lugar['ubicacion']['lat'], lugar['ubicacion']['lng'])}"
            await abrir(url_whatsapp(contacto["telefono"], texto_mensaje))

        page.run_task(enviar_alerta)
        numero = p.get("numeroEmergencia") or NUMERO_EMERGENCIA
        controles = [tarjeta(mensaje, texto("Quédate donde estás. Ya vienen a ayudarte.", 22, color=C["suave"], centrado=True),
                             borde=C["llamar"], columna={"horizontal_alignment": ft.CrossAxisAlignment.CENTER})]
        if contacto.get("telefono"):
            controles.append(boton_ancho(f"☎️  Llamar a {contacto['nombre']}", C["llamar"],
                                         lambda e: page.run_task(llamar, contacto["telefono"])))
            controles.append(boton_ancho(f"💬  Mandar dónde estoy a {contacto['nombre']}", C["llamar"],
                                         lambda e: page.run_task(mandar_mensaje), contorno=True))
        controles.append(boton_ancho(f"🚑  Llamar al {numero}", C["sos"], lambda e: page.run_task(llamar, numero), contorno=True))
        controles.append(boton_ancho("🏠  Volver al inicio", C["suave"], lambda e: page.navigate("/"), contorno=True))
        return vista("/ayuda", controles, volver=False)

    def vista_ajustes() -> ft.View:
        async def desvincular(_):
            memoria.desvincular_dispositivo()
            estado["paciente"] = None
            await mostrar_ruta()

        controles = [
            texto("Ajustes", 34, True),
            tarjeta(texto("Celular de", 18, color=C["suave"]), texto(estado["paciente"]["nombre"], 28, True)),
            tarjeta(texto("La ubicación se comparte cada 2 minutos mientras la app está abierta. Si la batería baja a 15% "
                          "o a 5%, se manda en ese momento y se avisa a la familia. Para que la app no se cierre, "
                          "activa «Fijar pantalla» en los ajustes del celular.", 18)),
            boton_ancho("Aviso de privacidad", C["familia"], lambda e: page.navigate("/privacidad"), contorno=True),
        ]
        if not MODO_DEMO:
            controles.append(boton_ancho("Desvincular este celular", C["sos"], desvincular, contorno=True))
        return vista("/ajustes", controles)

    # ------------------------------------------------------------ navegación

    async def mostrar_ruta(e=None):
        """Arma las pantallas según la ruta actual (por ejemplo "/familia/ana")."""
        ruta = page.route or "/"
        if not memoria.paciente_id:
            page.views.clear()
            page.views.append(vista_vincular())
            if ruta == "/privacidad":  # se puede leer el aviso antes de vincular
                page.views.append(vista_privacidad())
            page.update()
            return
        try:
            estado["paciente"] = await en_hilo(memoria.leer_paciente, memoria.paciente_id)
        except Exception as error:
            aviso(page, str(error), C["sos"])
        if not estado["paciente"]:
            memoria.desvincular_dispositivo()
            page.views.clear()
            page.views.append(vista_vincular())
            page.update()
            return
        vistas = [await vista_inicio()]
        if ruta.startswith("/familia"):
            vistas.append(await vista_familia())
            if ruta.count("/") == 2:
                vistas.append(await vista_ficha(ruta.split("/")[2]))
        elif ruta == "/pastillas":
            vistas.append(await vista_pastillas())
        elif ruta == "/dia":
            vistas.append(await vista_dia())
        elif ruta == "/donde":
            vistas.append(await vista_donde())
        elif ruta == "/ayuda":
            vistas.append(vista_ayuda())
        elif ruta == "/ajustes":
            vistas.append(vista_ajustes())
        elif ruta == "/privacidad":
            vistas += [vista_ajustes(), vista_privacidad()]
        page.views.clear()
        page.views.extend(vistas)
        page.update()

    async def al_volver(e: ft.ViewPopEvent):
        page.views.remove(e.view)
        await page.push_route(page.views[-1].route)

    # --------------------------------------------- ubicación y recordatorios

    async def rastrear():
        """Manda la ubicación y la batería cada 2 minutos mientras la app está abierta.

        La batería se revisa cada 30 segundos: si baja a 15% o a 5% (el celular está por apagarse), la
        ubicación se manda en ese momento, y el servidor crea una alerta para la familia con ella.
        """
        try:
            permiso = await geo.request_permission()
        except Exception as error:
            print("Sin GPS:", error)
            return
        if permiso in (ftg.GeolocatorPermissionStatus.DENIED, ftg.GeolocatorPermissionStatus.DENIED_FOREVER):
            aviso(page, "Sin permiso de ubicación: tu familia no podrá ver dónde estás.", C["sos"])
            return
        ultimo_envio = 0.0
        nivel_avisado = None  # "baja" o "critica": el último nivel por el que ya se mandó la ubicación
        while memoria.paciente_id:
            try:
                carga = (await bateria.get_battery_level()) / 100
            except Exception:
                carga = None
            nivel = None if carga is None else "critica" if carga <= BATERIA_CRITICA else "baja" if carga <= BATERIA_BAJA else None
            if carga is not None and carga >= BATERIA_RECUPERADA:
                nivel_avisado = None  # ya se cargó: la próxima vez que baje se vuelve a avisar
            por_bateria = nivel is not None and nivel != nivel_avisado and not (nivel == "baja" and nivel_avisado == "critica")
            if por_bateria or time.monotonic() - ultimo_envio >= MINUTOS_ENTRE_UBICACIONES * 60:
                try:
                    posicion = await geo.get_current_position()
                    await en_hilo(memoria.reportar_ubicacion, memoria.paciente_id, posicion.latitude, posicion.longitude,
                                  posicion.accuracy, carga)
                    ultimo_envio = time.monotonic()
                    if por_bateria:
                        nivel_avisado = nivel
                        await vibrador.heavy_impact()
                        await avisar_en_grande("🔋 Carga tu celular", "Tiene poca batería. Conéctalo al cargador. "
                                                                     "Tu familia ya sabe dónde estás.")
                except Exception as error:
                    print("No se pudo enviar la ubicación:", error)
            await asyncio.sleep(SEGUNDOS_ENTRE_REVISIONES_DE_BATERIA)

    async def recordatorios():
        """Cada 30 s revisa si toca una pastilla o empieza una actividad y lo avisa en grande."""
        cache: dict = {}
        while True:
            await asyncio.sleep(30)
            pid = memoria.paciente_id
            if not pid:
                continue
            try:
                # Medicinas y agenda se leen cada 5 min; las tomas cada vez (así se le pide menos al servidor).
                if not cache or (datetime.now() - cache["leido"]).total_seconds() > 300:
                    cache = {"medicamentos": await en_hilo(memoria.medicamentos, pid),
                             "agenda": await en_hilo(memoria.agenda, pid), "leido": datetime.now()}
                tomas, hechos = await asyncio.gather(en_hilo(memoria.tomas_de_hoy, pid), en_hilo(memoria.hechos_de_hoy, pid))
            except Exception as error:
                print("No se pudieron revisar los recordatorios:", error)
                continue
            hoy = dia_iso()
            for d in dosis_del_dia(cache["medicamentos"], tomas):
                clave = f"{hoy}-{d['medicamento']['id']}-{d['hora']}"
                if d["estado"] == "toca" and clave not in estado["avisados"]:
                    estado["avisados"].add(clave)
                    await avisar_en_grande(
                        "💊 Hora de tu pastilla", f"{d['medicamento']['nombre']}: {d['medicamento']['dosis']}",
                        "✔ Ya me la tomé", lambda d=d: memoria.registrar_toma(pid, d["medicamento"]["id"], d["hora"]),
                        d["medicamento"].get("foto"),
                    )
            minutos = a_minutos(hora_de())
            for a in actividades_del_dia(cache["agenda"], hechos):
                e = a["evento"]
                clave = f"{hoy}-{e['id']}"
                if a["estado"] != "hecha" and 0 <= minutos - a_minutos(e["hora"]) <= 5 and clave not in estado["avisados"]:
                    estado["avisados"].add(clave)
                    await avisar_en_grande("📅 Es la hora", f"{e['titulo']} ({hora_amigable(e['hora'])})",
                                           "✔ Ya lo hice", lambda e=e: memoria.marcar_hecho(pid, e["id"]))

    async def avisar_en_grande(titulo: str, cuerpo: str, texto_marcar: str | None = None, marcar=None, foto=None):
        """Aviso que ocupa la pantalla, con vibración. Con `marcar` tiene el botón para anotarlo como hecho."""
        await vibrador.vibrate()

        async def al_marcar(_):
            page.pop_dialog()
            await asyncio.sleep(0.4)  # que el aviso termine de cerrarse antes de mostrar el siguiente mensaje
            await en_hilo(marcar)
            aviso(page, "Muy bien. Ya quedó anotado.", C["llamar"])
            if (page.route or "/") in ("/", "/pastillas", "/dia"):
                await mostrar_ruta()

        contenido = [texto(cuerpo, 24)]
        if foto:
            contenido.insert(0, avatar("?", foto, 140, cuadrado=True))
        acciones = [ft.TextButton("Entendido", on_click=lambda e: page.pop_dialog())]
        if marcar:
            acciones.insert(0, ft.Button(texto_marcar, on_click=al_marcar, bgcolor=C["llamar"], color="white"))
        page.show_dialog(ft.AlertDialog(
            title=texto(titulo, 28, True), content=ft.Column(contenido, tight=True, spacing=10), actions=acciones,
        ))

    page.on_route_change = mostrar_ruta
    page.on_view_pop = al_volver
    await mostrar_ruta()
    page.run_task(recordatorios)
    if memoria.paciente_id:
        page.run_task(rastrear)


if __name__ == "__main__":
    ft.run(main)
