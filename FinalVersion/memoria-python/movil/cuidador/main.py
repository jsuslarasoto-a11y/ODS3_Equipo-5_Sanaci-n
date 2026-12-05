"""App del cuidador para celular (Flet): mapa, emergencias, agenda, medicinas, familia y equipo.

Desde la carpeta memoria-python:
    flet run movil/cuidador/main.py            -> en una ventana de la computadora
    flet run --web movil/cuidador/main.py      -> en el navegador
    flet run --android movil/cuidador/main.py  -> en el celular, con la app "Flet" (misma red Wi-Fi)
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # para encontrar comun.py

import flet as ft  # noqa: E402
import flet_map as ftm  # noqa: E402

from comun import aviso, avatar, en_hilo  # noqa: E402
from memoria import avisos  # noqa: E402
from memoria.api import Memoria  # noqa: E402
from memoria.config import MODO_DEMO, NUMERO_EMERGENCIA, RADIO_ZONA_PREDETERMINADO, SEGUNDOS_ACTUALIZACION  # noqa: E402
from memoria.fechas import (  # noqa: E402
    TEXTO_ESTADO_ACTIVIDAD,
    TEXTO_ESTADO_DOSIS,
    a_minutos,
    actividades_del_dia,
    ahora_ms,
    desde_ms,
    dia_iso,
    dia_siguiente,
    dosis_del_dia,
    fecha_larga,
    hace_cuanto,
    hora_amigable,
    hora_de,
    normalizar_hora,
)
from memoria.fotos import preparar_foto  # noqa: E402
from memoria.geo import url_como_llegar, url_ver_en_mapa  # noqa: E402
from memoria.modelos import DETALLE_ALERTA, ICONOS_EVENTO, ROLES, nombre_rol, texto_alerta  # noqa: E402
from memoria.privacidad import aviso_completo  # noqa: E402
from memoria.qr import qr_de_familiar, qr_de_vinculo, svg_qr, texto_identificacion  # noqa: E402

C = {
    "fondo": "#F3F5F7",
    "tarjeta": "#FFFFFF",
    "borde": "#DDE3E8",
    "texto": "#14212B",
    "suave": "#5B6770",
    "primario": "#1F5FBF",
    "peligro": "#C62828",
    "peligro_suave": "#FDECEC",
    "exito": "#1E7B34",
    "aviso": "#B04F00",
}
PARENTESCOS = ["Hija", "Hijo", "Esposa", "Esposo", "Nieta", "Nieto", "Hermana", "Hermano",
               "Sobrina", "Sobrino", "Amiga", "Amigo", "Vecina", "Vecino", "Médico", "Cuidadora"]
PESTANAS = [
    (ft.Icons.HOME_OUTLINED, "Inicio"),
    (ft.Icons.MAP_OUTLINED, "Ubicación"),
    (ft.Icons.CALENDAR_MONTH_OUTLINED, "Agenda"),
    (ft.Icons.MEDICATION_OUTLINED, "Medicinas"),
    (ft.Icons.GROUPS_OUTLINED, "Familia"),
    (ft.Icons.MORE_HORIZ, "Más"),
]


async def main(page: ft.Page):
    page.title = "Memoria Cuidador"
    page.bgcolor = C["fondo"]
    page.theme = ft.Theme(color_scheme_seed=C["primario"])
    page.theme_mode = ft.ThemeMode.LIGHT  # siempre claro, aunque el celular esté en modo oscuro

    memoria = Memoria("cuidador")
    lanzador = ft.UrlLauncher()
    vibrador = ft.HapticFeedback()
    selector_fotos = ft.FilePicker()
    portapapeles = ft.Clipboard()
    estado: dict = {"perfil": {}, "pacientes": [], "paciente": None, "pestana": 0, "datos": {},
                    "avisadas": set(), "desde": ahora_ms() - 60_000, "aviso_pendiente": False,
                    "correo_recuperar": "", "sin_ubicacion_avisada": None}

    # ------------------------------------------------------------ piezas

    def texto(valor, tamano=15, negrita=False, color=None) -> ft.Text:
        return ft.Text(valor, size=tamano, weight=ft.FontWeight.BOLD if negrita else ft.FontWeight.NORMAL,
                       color=color or C["texto"])

    def tarjeta(*controles, titulo=None, fondo=None) -> ft.Container:
        filas = [texto(titulo.upper(), 11, True, C["suave"])] if titulo else []
        return ft.Container(
            content=ft.Column(filas + list(controles), spacing=8), bgcolor=fondo or C["tarjeta"], padding=14,
            border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1, fondo or C["borde"]),
        )

    def boton(etiqueta, al_tocar, tipo="primario", icono=None) -> ft.Control:
        if tipo == "secundario":
            return ft.OutlinedButton(etiqueta, icon=icono, on_click=al_tocar)
        color = {"primario": C["primario"], "exito": C["exito"], "peligro": C["peligro"]}[tipo]
        return ft.Button(etiqueta, icon=icono, on_click=al_tocar, bgcolor=color, color="white")

    def fila(titulo, subtitulo="", al_tocar=None, izquierda=None, derecha=None) -> ft.ListTile:
        return ft.ListTile(title=texto(titulo, 15, True), subtitle=texto(subtitulo, 13, color=C["suave"]) if subtitulo else None,
                           leading=izquierda, trailing=derecha, on_click=al_tocar, content_padding=0)

    def vista(ruta, controles, titulo=None, barra=None, desplazable=True) -> ft.View:
        return ft.View(
            route=ruta, bgcolor=C["fondo"], padding=12, spacing=12, controls=controles,
            scroll=ft.ScrollMode.AUTO if desplazable else None, navigation_bar=barra,
            appbar=ft.AppBar(title=ft.Text(titulo, weight=ft.FontWeight.BOLD), bgcolor=C["primario"], color="white") if titulo else None,
        )

    async def abrir(url: str):
        try:
            await lanzador.launch_url(url)
        except Exception:
            aviso(page, "No se pudo abrir.", C["peligro"])

    def llamar(telefono: str):
        numero = "".join(c for c in telefono if c.isdigit() or c == "+")
        page.run_task(abrir, f"tel:{numero}")

    async def accion(funcion, *argumentos, mensaje="Guardado ✔", volver_a=None):
        """Ejecuta un cambio en el servidor, avisa y opcionalmente regresa a otra pantalla."""
        try:
            resultado = await en_hilo(funcion, *argumentos)
        except Exception as error:
            aviso(page, str(error), C["peligro"])
            return None
        aviso(page, mensaje, C["exito"])
        await cargar_datos()
        if volver_a is not None:
            await page.push_route(volver_a)
        else:
            await mostrar_ruta()
        return resultado

    def puede_editar() -> bool:
        return bool(estado["paciente"]) and memoria.puede_editar(estado["paciente"])

    def confirmar(titulo: str, texto_pregunta: str, si: str, al_aceptar):
        """Pregunta antes de algo que no se deshace fácil; `al_aceptar` es una función async."""
        async def aceptar(_):
            page.pop_dialog()
            # Se espera a que la ventana termine de cerrarse: si en ese instante aparece el aviso de abajo,
            # el celular puede dejarla dibujada.
            await asyncio.sleep(0.4)
            await al_aceptar()

        page.show_dialog(ft.AlertDialog(
            title=texto(titulo, 18, True), content=texto(texto_pregunta, 14),
            actions=[ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                     ft.TextButton(si, on_click=aceptar, style=ft.ButtonStyle(color=C["peligro"]))],
        ))

    def quien(marcado_por: str | None) -> str:
        """Quién marcó algo: el nombre del paciente si fue desde su app, o el del cuidador."""
        return estado["paciente"]["nombre"] if marcado_por in (None, "paciente") else marcado_por

    # -------------------------------------------------------------- datos

    async def cargar_inicio():
        estado["perfil"] = await en_hilo(memoria.perfil)
        estado["aviso_pendiente"] = memoria.aviso_pendiente(estado["perfil"])
        estado["pacientes"] = await en_hilo(memoria.mis_pacientes)
        estado["paciente"] = next((p for p in estado["pacientes"] if p["id"] == memoria.paciente_id), None)
        if not estado["paciente"] and estado["pacientes"]:
            estado["paciente"] = estado["pacientes"][0]
            memoria.elegir_paciente(estado["paciente"]["id"])

    async def cargar_datos():
        pid = estado["paciente"]["id"]
        consultas = {
            "paciente": (memoria.leer_paciente, pid), "alertas": (memoria.alertas, pid),
            "medicamentos": (memoria.medicamentos, pid), "tomas": (memoria.tomas_de_hoy, pid),
            "agenda": (memoria.agenda, pid), "hechos": (memoria.hechos_de_hoy, pid),
            "familiares": (memoria.familiares, pid),
            "equipo": (memoria.equipo, pid), "recorrido": (memoria.recorrido_de_hoy, pid),
        }
        resultados = await asyncio.gather(*(en_hilo(funcion, argumento) for funcion, argumento in consultas.values()))
        estado["datos"] = dict(zip(consultas, resultados))
        estado["paciente"] = estado["datos"]["paciente"] or estado["paciente"]

    # ------------------------------------------------------- inicio de sesión

    def vista_login() -> ft.View:
        modo = {"registro": False}
        nombre = ft.TextField(label="Tu nombre", visible=False)
        telefono = ft.TextField(label="Tu teléfono", keyboard_type=ft.KeyboardType.PHONE, visible=False)
        correo = ft.TextField(label="Correo", keyboard_type=ft.KeyboardType.EMAIL, value=estado["correo_recuperar"])
        contrasena = ft.TextField(label="Contraseña", password=True, can_reveal_password=True)
        acepta = ft.Checkbox(label="Acepto el aviso de privacidad", value=False, visible=False)
        leer_aviso = ft.TextButton("Leer el aviso de privacidad", on_click=lambda e: page.navigate("/privacidad"), visible=False)
        mensaje = texto("", 13, True, C["peligro"])
        enviar = ft.Button("Entrar", bgcolor=C["primario"], color="white")

        def cambiar(e):
            modo["registro"] = e.control.selected[0] == "registro"
            nombre.visible = telefono.visible = acepta.visible = leer_aviso.visible = modo["registro"]
            enviar.content = "Crear cuenta" if modo["registro"] else "Entrar"
            page.update()

        async def entrar(_):
            mensaje.value, mensaje.color = "Un momento…", C["suave"]
            mensaje.update()
            try:
                if modo["registro"]:
                    await en_hilo(memoria.registrar_cuidador, nombre.value or "", telefono.value or "", correo.value or "",
                                  contrasena.value or "", bool(acepta.value))
                else:
                    await en_hilo(memoria.iniciar_sesion, correo.value or "", contrasena.value or "")
            except Exception as error:
                mensaje.value, mensaje.color = str(error), C["peligro"]
                mensaje.update()
                return
            await arrancar()

        async def recuperar(_):
            try:
                await en_hilo(memoria.recuperar_contrasena, correo.value or "")
            except Exception as error:
                mensaje.value, mensaje.color = str(error), C["peligro"]
                return mensaje.update()
            estado["correo_recuperar"] = (correo.value or "").strip()
            await page.push_route("/restablecer")

        enviar.on_click = entrar
        return vista("/login", [
            ft.Container(height=30),
            texto("Memoria Cuidador", 28, True),
            texto("Ubicación, medicinas, agenda y emergencias en un solo lugar.", 14, color=C["suave"]),
            ft.SegmentedButton(segments=[ft.Segment(value="entrar", label="Ya tengo cuenta"),
                                         ft.Segment(value="registro", label="Crear cuenta")],
                               selected=["entrar"], on_change=cambiar),
            nombre, telefono, correo, contrasena, acepta, leer_aviso, mensaje, enviar,
            ft.TextButton("¿Olvidaste tu contraseña?", on_click=recuperar),
        ])

    def vista_restablecer() -> ft.View:
        """Escribir el código que llegó por correo y la contraseña nueva."""
        correo = estado["correo_recuperar"]
        codigo = ft.TextField(label="Código de 6 números", keyboard_type=ft.KeyboardType.NUMBER, max_length=6)
        nueva = ft.TextField(label="Contraseña nueva", password=True, can_reveal_password=True)
        mensaje = texto("Si no llega en unos minutos, revisa la carpeta de spam.", 13, color=C["suave"])

        async def guardar(_):
            try:
                await en_hilo(memoria.restablecer_contrasena, correo, codigo.value or "", nueva.value or "")
            except Exception as error:
                mensaje.value, mensaje.color = str(error), C["peligro"]
                return mensaje.update()
            aviso(page, "Contraseña nueva guardada ✔", C["exito"])
            await page.push_route("/")
            await arrancar()

        return vista("/restablecer", [
            texto(f"Te mandamos un código a {correo}.", 15, True), codigo, nueva, mensaje,
            boton("Guardar y entrar", guardar, icono=ft.Icons.LOCK_RESET),
        ], titulo="Contraseña nueva")

    def vista_privacidad() -> ft.View:
        controles = []
        for titulo, parrafo in aviso_completo():
            controles += [texto(titulo, 15, True, C["primario"]), texto(parrafo, 13)]
        return vista("/privacidad", controles, titulo="Aviso de privacidad")

    def vista_aceptar_aviso() -> ft.View:
        """Antes de usar la app hay que aceptar el aviso de privacidad (y otra vez si cambia)."""
        async def aceptar(_):
            await en_hilo(memoria.aceptar_aviso)
            await arrancar()

        controles = [texto("Memoria guarda datos de salud y la ubicación de la persona que cuidas. Antes de continuar, "
                           "lee el aviso de privacidad y acéptalo.", 14, True)]
        for titulo, parrafo in aviso_completo():
            controles += [texto(titulo, 15, True, C["primario"]), texto(parrafo, 13)]
        controles.append(boton("Acepto el aviso de privacidad", aceptar, icono=ft.Icons.CHECK))
        if not MODO_DEMO:
            controles.append(boton("Cerrar sesión", lambda e: page.run_task(cerrar_sesion), "secundario"))
        return vista("/aviso", controles, titulo="Aviso de privacidad")

    def vista_bienvenida() -> ft.View:
        nombre = ft.TextField(label="Nombre de la persona")
        telefono = ft.TextField(label="Su teléfono (opcional)", keyboard_type=ft.KeyboardType.PHONE)
        consiente = ft.Checkbox(label="Tengo el consentimiento de esta persona (o soy su familiar o tutor) y acepto el aviso "
                                      "de privacidad en su nombre.", value=False)
        codigo = ft.TextField(label="Código de invitación", capitalization=ft.TextCapitalization.CHARACTERS, max_length=6)

        async def crear(_):
            if not consiente.value:
                return aviso(page, "Marca la casilla del consentimiento para registrarla.", C["peligro"])
            if await accion(memoria.crear_paciente, nombre.value or "", telefono.value or "", mensaje="Paciente registrado ✔", volver_a="/") is not None:
                await arrancar()

        async def unirse(_):
            if await accion(memoria.unirse_como_cuidador, codigo.value or "", mensaje="Te uniste al equipo ✔", volver_a="/") is not None:
                await arrancar()

        controles = [
            tarjeta(texto("Crea su perfil. Después podrás vincular su celular y agregar familia, medicinas y agenda.", 13, color=C["suave"]),
                    nombre, telefono, consiente,
                    ft.TextButton("Leer el aviso de privacidad", on_click=lambda e: page.navigate("/privacidad")),
                    boton("Registrar", crear), titulo="Registrar a la persona que cuido"),
            tarjeta(texto("Escribe el código que te compartió otro cuidador.", 13, color=C["suave"]),
                    codigo, boton("Unirme", unirse, "secundario"), titulo="Me invitaron a un equipo"),
        ]
        if not MODO_DEMO and not estado["pacientes"]:
            controles.append(boton("Cerrar sesión", lambda e: page.run_task(cerrar_sesion), "peligro"))
        return vista("/bienvenida", controles, titulo="Agregar paciente")

    async def cerrar_sesion():
        memoria.cerrar_sesion()
        await arrancar()

    # ------------------------------------------------------------- pestañas

    def pestana_inicio() -> list:
        p = estado["paciente"]
        d = estado["datos"]
        controles = []
        for alerta in d.get("alertas", []):
            if alerta.get("atendida"):
                continue
            controles.append(tarjeta(
                texto(texto_alerta(alerta, p["nombre"]), 18, True, C["peligro"]),
                texto(f"{DETALLE_ALERTA.get(alerta.get('tipo'), '')} · {hace_cuanto(alerta['ts'])}", 13, color=C["suave"]),
                ft.Row([
                    boton("Ver en mapa", lambda e: cambiar_pestana(1), "peligro"),
                    boton("Ya está atendida", lambda e, a=alerta: page.run_task(
                        accion, memoria.marcar_alerta_atendida, p["id"], a["id"], estado["perfil"].get("nombre", "")), "secundario"),
                ], wrap=True),
                fondo=C["peligro_suave"],
            ))
        if avisos.minutos_sin_ubicacion(p) is not None:
            controles.append(tarjeta(
                texto(f"⚠ No hay ubicación de {p['nombre']} desde {hace_cuanto(p['ubicacion']['ts'])}", 16, True, C["aviso"]),
                texto("Su celular puede estar apagado, sin batería o sin señal.", 13),
                fondo="#FFF3E6",
            ))
        ubicacion = p.get("ubicacion")
        lineas = [texto(p["nombre"], 20, True),
                  texto(f"Ubicación {hace_cuanto(ubicacion['ts'])}" if ubicacion else "Sin ubicación todavía", 13, color=C["suave"])]
        if p.get("bateria") is not None:
            lineas.append(texto(f"🔋 Batería {round(p['bateria'] * 100)}%", 13, True, C["peligro"] if p["bateria"] < 0.2 else C["exito"]))
        if not p.get("dispositivoUid"):
            lineas.append(texto("Su celular no está vinculado (Más → Celular del paciente)", 13, color=C["aviso"]))
        acciones = []
        if p.get("telefono"):
            acciones.append(boton("Llamar", lambda e: llamar(p["telefono"]), "exito", ft.Icons.PHONE))
        if ubicacion:
            acciones.append(boton("Cómo llegar", lambda e: page.run_task(abrir, url_como_llegar(ubicacion["lat"], ubicacion["lng"])),
                                  "secundario", ft.Icons.DIRECTIONS))
        controles.append(tarjeta(ft.Row([avatar(p["nombre"], p.get("foto"), 64), ft.Column(lineas, spacing=2, expand=True)]),
                                 ft.Row(acciones, wrap=True)))
        dosis = dosis_del_dia(d.get("medicamentos", []), d.get("tomas", []))
        controles.append(tarjeta(
            *[fila(f"{hora_amigable(x['hora'])} · {x['medicamento']['nombre']}", TEXTO_ESTADO_DOSIS[x["estado"]]) for x in dosis]
            or [texto("No hay medicinas registradas.", 13, color=C["suave"])],
            titulo="Medicinas de hoy",
        ))
        actividades = actividades_del_dia(d.get("agenda", []), d.get("hechos", []))
        controles.append(tarjeta(
            *[fila(a["evento"]["titulo"], f"{hora_amigable(a['evento']['hora'])} · {TEXTO_ESTADO_ACTIVIDAD[a['estado']]}")
              for a in actividades]
            or [texto("No hay actividades para hoy.", 13, color=C["suave"])],
            titulo="Agenda de hoy",
        ))
        return controles

    def pestana_mapa() -> list:
        p = estado["paciente"]
        ubicacion = p.get("ubicacion")
        if not ubicacion:
            return [tarjeta(texto(f"Todavía no hay ubicación de {p['nombre']}. Vincula su celular y acepta el permiso de ubicación.", 15))]
        punto = ftm.MapLatitudeLongitude(ubicacion["lat"], ubicacion["lng"])
        recorrido = [ftm.MapLatitudeLongitude(r["lat"], r["lng"]) for r in estado["datos"].get("recorrido", [])]
        capas = [
            # Mapa de OpenStreetMap: gratuito y sin clave de Google.
            ftm.TileLayer(url_template="https://tile.openstreetmap.org/{z}/{x}/{y}.png", user_agent_package_name="mx.memoria.cuidador"),
        ]
        zona = p.get("zonaSegura")
        if zona and zona.get("activa", True):
            capas.append(ftm.CircleLayer(circles=[ftm.CircleMarker(
                radius=zona["radio"], coordinates=ftm.MapLatitudeLongitude(zona["lat"], zona["lng"]), use_radius_in_meter=True,
                color=ft.Colors.with_opacity(0.12, C["exito"]), border_color=C["exito"], border_stroke_width=3,
            )]))
        if len(recorrido) >= 2:
            capas.append(ftm.PolylineLayer(polylines=[ftm.PolylineMarker(coordinates=recorrido, color=C["primario"], stroke_width=4)]))
        capas += [
            ftm.MarkerLayer(markers=[ftm.Marker(content=ft.Icon(ft.Icons.LOCATION_ON, color=C["peligro"], size=44), coordinates=punto)]),
            ftm.SimpleAttribution(text="© OpenStreetMap"),
        ]
        return [
            ft.Container(ftm.Map(initial_center=punto, initial_zoom=16, layers=capas), height=420,
                         border_radius=ft.BorderRadius.all(14), clip_behavior=ft.ClipBehavior.HARD_EDGE),
            tarjeta(
                texto(f"{p['nombre']} estaba aquí {hace_cuanto(ubicacion['ts'])}, a las "
                      f"{hora_amigable(hora_de(desde_ms(ubicacion['ts'])))}.", 14),
                ft.Row([
                    boton("Cómo llegar", lambda e: page.run_task(abrir, url_como_llegar(ubicacion["lat"], ubicacion["lng"])), icono=ft.Icons.DIRECTIONS),
                    boton("Google Maps", lambda e: page.run_task(abrir, url_ver_en_mapa(ubicacion["lat"], ubicacion["lng"])), "secundario", ft.Icons.MAP),
                ], wrap=True),
                texto("La línea azul es su recorrido de hoy; el círculo verde, su zona segura.", 12, color=C["suave"]),
            ),
            boton("Zona segura y domicilio", lambda e: page.navigate("/zona"), "secundario", ft.Icons.HOME_WORK)
            if puede_editar() else ft.Container(),
        ]

    def pestana_agenda() -> list:
        hoy = dia_iso()
        eventos = estado["datos"].get("agenda", [])
        diarios = sorted((e for e in eventos if e.get("repetir") == "diario"), key=lambda e: a_minutos(e["hora"]))
        de_un_dia = sorted((e for e in eventos if e.get("repetir") == "unaVez" and (e.get("fecha") or "") >= hoy),
                           key=lambda e: (e["fecha"], a_minutos(e["hora"])))
        icono = lambda e: texto(ICONOS_EVENTO.get(e.get("icono"), ("⭐", ""))[0], 22)  # noqa: E731
        abrir_evento = lambda e, eid: page.navigate(f"/evento/{eid}") if puede_editar() else None  # noqa: E731
        pid = estado["paciente"]["id"]

        def casilla(a: dict) -> ft.Control:
            """Marcar lo que ya se hizo; desmarcar solo familiares y médicos."""
            if a["estado"] == "hecha":
                if not puede_editar():
                    return ft.Icon(ft.Icons.CHECK_CIRCLE, color=C["exito"])
                return ft.IconButton(ft.Icons.CHECK_CIRCLE, icon_color=C["exito"], tooltip="Desmarcar",
                                     on_click=lambda e: page.run_task(accion, memoria.desmarcar_hecho, pid, a["evento"]["id"],
                                                                      mensaje="Actividad desmarcada"))
            return ft.IconButton(ft.Icons.RADIO_BUTTON_UNCHECKED, icon_color=C["suave"], tooltip="Marcar como hecha",
                                 on_click=lambda e: page.run_task(accion, memoria.marcar_hecho, pid, a["evento"]["id"],
                                                                  estado["perfil"].get("nombre", "Cuidador"), mensaje="Actividad hecha ✔"))

        hoy_lista = []
        for a in actividades_del_dia(eventos, estado["datos"].get("hechos", [])):
            detalle = TEXTO_ESTADO_ACTIVIDAD[a["estado"]]
            if a["hecho"]:
                detalle += f" a las {hora_amigable(hora_de(desde_ms(a['hecho']['hechoEn'])))} ({quien(a['hecho'].get('marcadoPor'))})"
            hoy_lista.append(fila(a["evento"]["titulo"], f"{hora_amigable(a['evento']['hora'])} · {detalle}",
                                  izquierda=icono(a["evento"]), derecha=casilla(a)))
        controles = [tarjeta(*hoy_lista or [texto("Hoy no hay actividades.", 13, color=C["suave"])], titulo="Hoy")]
        if puede_editar():
            controles.append(boton("Agregar actividad", lambda e: page.navigate("/evento/nuevo"), icono=ft.Icons.ADD))
        controles.append(tarjeta(*[fila(e["titulo"], hora_amigable(e["hora"]), lambda ev, i=e["id"]: abrir_evento(ev, i), icono(e)) for e in diarios]
                                 or [texto("Sin rutina diaria todavía.", 13, color=C["suave"])], titulo="Todos los días"))
        controles.append(tarjeta(*[fila(e["titulo"], f"{'Hoy' if e['fecha'] == hoy else e['fecha']} · {hora_amigable(e['hora'])}",
                                        lambda ev, i=e["id"]: abrir_evento(ev, i), icono(e)) for e in de_un_dia]
                                 or [texto("Sin citas ni visitas próximas.", 13, color=C["suave"])], titulo="Fechas específicas"))
        return controles

    def pestana_medicinas() -> list:
        d = estado["datos"]
        pid = estado["paciente"]["id"]
        filas_hoy = []
        for x in dosis_del_dia(d.get("medicamentos", []), d.get("tomas", [])):
            detalle = TEXTO_ESTADO_DOSIS[x["estado"]]
            if x["estado"] == "tomada":
                detalle += f" a las {hora_amigable(hora_de(desde_ms(x['toma']['tomadaEn'])))} ({quien(x['toma'].get('marcadaPor'))})"
                derecha = ft.IconButton(
                    ft.Icons.CHECK_CIRCLE, tooltip="Desmarcar", icon_color=C["exito"], disabled=not puede_editar(),
                    on_click=lambda e, x=x: confirmar(
                        "Desmarcar", f"¿Desmarcar {x['medicamento']['nombre']} de las {hora_amigable(x['hora'])}? Volverá "
                                     "a aparecer como pendiente y a recordarse.", "Desmarcar",
                        lambda: accion(memoria.desmarcar_toma, pid, x["medicamento"]["id"], x["hora"], mensaje="Dosis desmarcada")),
                )
            else:
                derecha = ft.IconButton(
                    ft.Icons.RADIO_BUTTON_UNCHECKED, tooltip="Marcar como tomada", icon_color=C["suave"],
                    on_click=lambda e, x=x: page.run_task(accion, memoria.registrar_toma, pid, x["medicamento"]["id"], x["hora"],
                                                          estado["perfil"].get("nombre", "Cuidador"), mensaje="Dosis tomada ✔"),
                )
            filas_hoy.append(fila(f"{hora_amigable(x['hora'])} · {x['medicamento']['nombre']}", detalle,
                                  izquierda=avatar(x["medicamento"]["nombre"], x["medicamento"].get("foto"), 36, cuadrado=True),
                                  derecha=derecha))
        controles = [tarjeta(*filas_hoy or [texto("No hay tomas para hoy.", 13, color=C["suave"])], titulo="Hoy")]
        if puede_editar():
            controles.append(boton("Agregar medicamento", lambda e: page.navigate("/medicamento/nuevo"), icono=ft.Icons.ADD))
        controles.append(tarjeta(*[
            fila(m["nombre"] + ("" if m.get("activo", True) else " (pausado)"),
                 f"{m.get('dosis', '')} · {', '.join(hora_amigable(h) for h in m.get('horarios', []))}",
                 (lambda e, i=m["id"]: page.navigate(f"/medicamento/{i}")) if puede_editar() else None,
                 avatar(m["nombre"], m.get("foto"), 40, cuadrado=True))
            for m in d.get("medicamentos", [])
        ] or [texto("Agrega sus medicinas y su celular le recordará tomarlas.", 13, color=C["suave"])], titulo="Medicamentos"))
        return controles

    def pestana_familia() -> list:
        controles = [texto("Agrega a las personas cercanas con foto. Cada una tiene un QR: al escanearlo, "
                           "la app del paciente muestra quién es.", 13, color=C["suave"])]
        if puede_editar():
            controles.append(boton("Agregar familiar", lambda e: page.navigate("/familiar/nuevo"), icono=ft.Icons.PERSON_ADD))
        controles.append(tarjeta(*[
            fila(f["nombre"], " · ".join(x for x in (f.get("parentesco", ""), f"{f['edad']} años" if f.get("edad") else "") if x),
                 (lambda e, i=f["id"]: page.navigate(f"/familiar/{i}")) if puede_editar() else None,
                 avatar(f["nombre"], f.get("foto"), 44),
                 ft.IconButton(ft.Icons.QR_CODE_2, tooltip="Ver QR", on_click=lambda e, i=f["id"]: page.navigate(f"/qr/{i}")))
            for f in estado["datos"].get("familiares", [])
        ] or [texto("Todavía no hay familiares.", 13, color=C["suave"])]))
        return controles

    def pestana_mas() -> list:
        p = estado["paciente"]
        rol = nombre_rol(memoria.rol_en(p) or "")
        opciones = [
            fila(p["nombre"], f"Tu rol: {rol}", (lambda e: page.navigate("/datos")) if puede_editar() else None, avatar(p["nombre"], p.get("foto"), 44)),
            fila("Celular del paciente", "Vinculado ✔" if p.get("dispositivoUid") else "Sin vincular",
                 (lambda e: page.navigate("/vincular")) if puede_editar() else None, ft.Icon(ft.Icons.PHONE_ANDROID)),
            fila("Zona segura y domicilio", "Te avisamos si sale de su zona" if p.get("zonaSegura") else "Sin zona segura todavía",
                 (lambda e: page.navigate("/zona")) if puede_editar() else None, ft.Icon(ft.Icons.HOME_WORK)),
            fila("Tarjeta de identificación", "QR para su cartera o pulsera", lambda e: page.navigate("/identificacion"),
                 ft.Icon(ft.Icons.BADGE)),
            fila("Bitácora", "Notas compartidas entre cuidadores", lambda e: page.navigate("/bitacora"), ft.Icon(ft.Icons.MENU_BOOK)),
            fila("Aviso de privacidad", "Qué datos se guardan y quién los ve", lambda e: page.navigate("/privacidad"),
                 ft.Icon(ft.Icons.PRIVACY_TIP)),
        ]

        def quitar(m: dict):
            async def hacerlo():
                await accion(memoria.quitar_del_equipo, p["id"], m["id"], mensaje=f"{m['nombre']} ya no está en el equipo")
            confirmar("Quitar del equipo", f"{m['nombre']} dejará de ver a {p['nombre']} y de recibir sus alertas. Puede volver "
                                           "si alguien le manda otro código.", "Quitar", hacerlo)

        equipo = []
        for m in estado["datos"].get("equipo", []):
            es_yo = m["id"] == memoria.uid
            botones = []
            if m.get("telefono") and not es_yo:
                botones.append(ft.IconButton(ft.Icons.PHONE, tooltip="Llamar", on_click=lambda e, t=m["telefono"]: llamar(t)))
            if memoria.es_familiar(p) and not es_yo:
                botones.append(ft.IconButton(ft.Icons.PERSON_REMOVE, tooltip="Quitar del equipo", icon_color=C["peligro"],
                                             on_click=lambda e, m=m: quitar(m)))
            equipo.append(fila(m["nombre"] + (" (tú)" if es_yo else ""), nombre_rol(m.get("rol", "")),
                               derecha=ft.Row(botones, tight=True, spacing=0) if botones else None,
                               izquierda=avatar(m["nombre"], None, 36)))
        if puede_editar():
            equipo.append(boton("Invitar a alguien", lambda e: page.navigate("/invitar"), "secundario", ft.Icons.PERSON_ADD))

        async def salir_del_equipo():
            try:
                await en_hilo(memoria.dejar_de_cuidar, p["id"])
            except Exception as error:
                return aviso(page, str(error), C["peligro"])
            aviso(page, f"Ya no cuidas a {p['nombre']}", C["exito"])
            estado["paciente"], estado["pestana"] = None, 0
            await page.push_route("/")
            await arrancar()

        equipo.append(boton(f"Dejar de cuidar a {p['nombre']}", lambda e: confirmar(
            "Dejar de cuidar", f"Ya no verás a {p['nombre']} ni recibirás sus alertas. El resto del equipo la sigue cuidando, "
                               "y puedes volver con un código de invitación.", "Dejar de cuidar", salir_del_equipo),
            "secundario", ft.Icons.LOGOUT))
        controles = [tarjeta(*opciones, titulo="Paciente"), tarjeta(*equipo, titulo="Equipo de cuidado")]
        if len(estado["pacientes"]) > 1:
            controles.append(tarjeta(*[
                fila(x["nombre"], "Cambiar a esta persona", lambda e, i=x["id"]: page.run_task(cambiar_paciente, i), avatar(x["nombre"], x.get("foto"), 36))
                for x in estado["pacientes"] if x["id"] != p["id"]
            ], titulo="Cambiar de paciente"))
        controles.append(boton("Cuidar a otra persona", lambda e: page.navigate("/bienvenida"), "secundario", ft.Icons.GROUP_ADD))
        if not MODO_DEMO:
            controles.append(boton("Cerrar sesión", lambda e: page.run_task(cerrar_sesion), "peligro", ft.Icons.LOGOUT))
        return controles

    async def cambiar_paciente(pid):
        memoria.elegir_paciente(pid)
        await arrancar()

    def cambiar_pestana(indice: int):
        estado["pestana"] = indice
        page.run_task(mostrar_ruta)

    def vista_principal() -> ft.View:
        constructores = [pestana_inicio, pestana_mapa, pestana_agenda, pestana_medicinas, pestana_familia, pestana_mas]
        barra = ft.NavigationBar(
            selected_index=estado["pestana"],
            destinations=[ft.NavigationBarDestination(icon=icono, label=nombre) for icono, nombre in PESTANAS],
            on_change=lambda e: cambiar_pestana(e.control.selected_index),
        )
        controles = constructores[estado["pestana"]]()
        if MODO_DEMO:
            controles.insert(0, ft.Container(ft.Text("Modo demostración: datos de ejemplo.", size=12, color="#5B4300"),
                                             bgcolor="#FFF4C2", padding=8, border_radius=ft.BorderRadius.all(8)))
        return vista("/", controles, titulo=f"{PESTANAS[estado['pestana']][1]} · {estado['paciente']['nombre']}", barra=barra)

    # ------------------------------------------------------------ formularios

    async def pedir_foto(destino: dict, vista_previa: ft.Container):
        archivos = await selector_fotos.pick_files(file_type=ft.FilePickerFileType.IMAGE, with_data=True)
        if not archivos:
            return
        archivo = archivos[0]
        try:
            datos = archivo.bytes or Path(archivo.path).read_bytes()
            destino["foto"] = preparar_foto(datos)
        except Exception as error:
            aviso(page, str(error), C["peligro"])
            return
        vista_previa.content = avatar("?", destino["foto"], 96, cuadrado=True)
        vista_previa.update()

    def campo_foto(destino: dict, nombre: str) -> ft.Row:
        vista_previa = ft.Container(avatar(nombre or "?", destino.get("foto"), 96, cuadrado=True))

        def quitar(_):
            destino["foto"] = None
            vista_previa.content = avatar(nombre or "?", None, 96, cuadrado=True)
            vista_previa.update()

        return ft.Row([vista_previa, ft.Column([
            boton("Elegir foto", lambda e: page.run_task(pedir_foto, destino, vista_previa), "secundario", ft.Icons.PHOTO),
            ft.TextButton("Quitar", on_click=quitar),
        ])])

    def botones_formulario(guardar, borrar=None) -> ft.Row:
        filas = [boton("Guardar", guardar, icono=ft.Icons.SAVE)]
        if borrar:
            filas.append(boton("Borrar", borrar, "peligro", ft.Icons.DELETE))
        return ft.Row(filas, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    def vista_familiar(familiar_id: str) -> ft.View:
        pid = estado["paciente"]["id"]
        actual = next((f for f in estado["datos"].get("familiares", []) if f["id"] == familiar_id), {})
        datos = {"foto": actual.get("foto")}
        nombre = ft.TextField(label="Nombre", value=actual.get("nombre", ""))
        parentesco = ft.Dropdown(label=f"¿Qué es de {estado['paciente']['nombre']}?", value=actual.get("parentesco") or None,
                                 editable=True, options=[ft.DropdownOption(key=p, text=p) for p in PARENTESCOS])
        edad = ft.TextField(label="Edad", value=str(actual.get("edad") or ""), keyboard_type=ft.KeyboardType.NUMBER)
        telefono = ft.TextField(label="Teléfono (para que pueda llamarle)", value=actual.get("telefono", ""), keyboard_type=ft.KeyboardType.PHONE)
        notas = ft.TextField(label="Datos que le ayuden a recordar", value=actual.get("notas", ""), multiline=True, min_lines=3)

        async def guardar(_):
            if not (nombre.value or "").strip():
                return aviso(page, "Escribe el nombre.", C["peligro"])
            nuevos = {"nombre": nombre.value.strip(), "parentesco": (parentesco.value or "").strip(),
                      "edad": int(edad.value) if (edad.value or "").isdigit() else None,
                      "telefono": (telefono.value or "").strip(), "notas": (notas.value or "").strip(), "foto": datos["foto"]}
            nuevo_id = await accion(memoria.guardar_familiar, pid, nuevos, actual.get("id"), mensaje="Familiar guardado ✔", volver_a="/")
            if nuevo_id and not actual:
                await page.push_route(f"/qr/{nuevo_id}")  # al crear a alguien se pasa directo a su QR

        async def borrar(_):
            await accion(memoria.borrar, pid, "familiares", familiar_id, mensaje="Familiar borrado", volver_a="/")

        return vista(f"/familiar/{familiar_id}", [
            campo_foto(datos, actual.get("nombre", "")), nombre, parentesco, edad, telefono, notas,
            botones_formulario(guardar, borrar if actual else None),
        ], titulo="Familiar")

    def vista_qr(familiar_id: str) -> ft.View:
        familiar = next((f for f in estado["datos"].get("familiares", []) if f["id"] == familiar_id), None)
        if not familiar:
            return vista(f"/qr/{familiar_id}", [texto("No se encontró a este familiar.")], titulo="Código QR")
        return vista(f"/qr/{familiar_id}", [tarjeta(
            ft.Column([
                avatar(familiar["nombre"], familiar.get("foto"), 120, cuadrado=True),
                texto(familiar["nombre"], 24, True), texto(familiar.get("parentesco", ""), 16, True, C["primario"]),
                ft.Image(src=svg_qr(qr_de_familiar(familiar_id), 240), width=240, height=240),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            texto(f"Imprime este código y pégalo junto a una foto de {familiar['nombre']}. Para imprimir una tarjeta "
                  "lista para recortar, usa la versión de computadora (pestaña Familia).", 13, color=C["suave"]),
        )], titulo="Código QR")

    def vista_medicamento(medicamento_id: str) -> ft.View:
        pid = estado["paciente"]["id"]
        actual = next((m for m in estado["datos"].get("medicamentos", []) if m["id"] == medicamento_id), {})
        datos = {"foto": actual.get("foto")}
        nombre = ft.TextField(label="Nombre", value=actual.get("nombre", ""))
        dosis = ft.TextField(label="Dosis", value=actual.get("dosis", ""), hint_text="1 tableta de 10 mg")
        horarios = ft.TextField(label="Horarios", value=", ".join(actual.get("horarios", [])), hint_text="08:00, 20:00")
        indicaciones = ft.TextField(label="Indicaciones", value=actual.get("indicaciones", ""), hint_text="Con el desayuno")
        activo = ft.Switch(label="Recordatorios activos", value=actual.get("activo", True))

        async def guardar(_):
            horas = [normalizar_hora(h) for h in (horarios.value or "").split(",") if h.strip()]
            if not (nombre.value or "").strip() or not horas:
                return aviso(page, "Falta el nombre o al menos un horario.", C["peligro"])
            if None in horas:
                return aviso(page, "Escribe los horarios como 08:00, 20:00.", C["peligro"])
            nuevos = {"nombre": nombre.value.strip(), "dosis": (dosis.value or "").strip(), "horarios": sorted(set(horas), key=a_minutos),
                      "indicaciones": (indicaciones.value or "").strip(), "activo": activo.value, "foto": datos["foto"]}
            await accion(memoria.guardar_medicamento, pid, nuevos, actual.get("id"), mensaje="Medicamento guardado ✔", volver_a="/")

        async def borrar(_):
            await accion(memoria.borrar, pid, "medicamentos", medicamento_id, mensaje="Medicamento borrado", volver_a="/")

        return vista(f"/medicamento/{medicamento_id}", [
            texto("Foto de la pastilla o la caja (ayuda a reconocerla):", 13, color=C["suave"]),
            campo_foto(datos, actual.get("nombre", "")), nombre, dosis, horarios, indicaciones, activo,
            botones_formulario(guardar, borrar if actual else None),
        ], titulo="Medicamento")

    def vista_evento(evento_id: str) -> ft.View:
        pid = estado["paciente"]["id"]
        actual = next((e for e in estado["datos"].get("agenda", []) if e["id"] == evento_id), {})
        titulo = ft.TextField(label="¿Qué es?", value=actual.get("titulo", ""), hint_text="Visita de Ana")
        icono = ft.Dropdown(label="Tipo", value=actual.get("icono", "actividad"),
                            options=[ft.DropdownOption(key=clave, text=f"{emoji} {nombre}") for clave, (emoji, nombre) in ICONOS_EVENTO.items()])
        hora = ft.TextField(label="Hora", value=actual.get("hora", ""), hint_text="17:00")
        repetir = ft.SegmentedButton(segments=[ft.Segment(value="diario", label="Todos los días"), ft.Segment(value="unaVez", label="Un día")],
                                     selected=[actual.get("repetir", "diario")])
        fecha = ft.TextField(label="Fecha (AAAA-MM-DD)", value=actual.get("fecha") or dia_iso())
        notas = ft.TextField(label="Notas (opcional)", value=actual.get("notas", ""))

        def poner_fecha(valor):
            fecha.value = valor
            fecha.update()

        async def guardar(_):
            hora_valida = normalizar_hora(hora.value or "")
            modo = repetir.selected[0]
            if not (titulo.value or "").strip() or not hora_valida:
                return aviso(page, "Escribe la actividad y la hora como 08:00.", C["peligro"])
            nuevos = {"titulo": titulo.value.strip(), "icono": icono.value or "otro", "hora": hora_valida, "repetir": modo,
                      "fecha": (fecha.value or "").strip() if modo == "unaVez" else None, "notas": (notas.value or "").strip()}
            await accion(memoria.guardar_evento, pid, nuevos, actual.get("id"), mensaje="Actividad guardada ✔", volver_a="/")

        async def borrar(_):
            await accion(memoria.borrar, pid, "agenda", evento_id, mensaje="Actividad borrada", volver_a="/")

        return vista(f"/evento/{evento_id}", [
            titulo, icono, hora, repetir, fecha,
            ft.Row([ft.TextButton("Hoy", on_click=lambda e: poner_fecha(dia_iso())),
                    ft.TextButton("Mañana", on_click=lambda e: poner_fecha(dia_siguiente()))]),
            notas, botones_formulario(guardar, borrar if actual else None),
        ], titulo="Actividad")

    def vista_datos() -> ft.View:
        p = estado["paciente"]
        contacto = p.get("contactoPrincipal") or {}
        datos = {"foto": p.get("foto")}
        nombre = ft.TextField(label="Nombre (como le gusta que le digan)", value=p["nombre"])
        telefono = ft.TextField(label="Su teléfono", value=p.get("telefono", ""), keyboard_type=ft.KeyboardType.PHONE)
        contacto_nombre = ft.TextField(label="Contacto principal", value=contacto.get("nombre", ""))
        contacto_telefono = ft.TextField(label="Teléfono del contacto", value=contacto.get("telefono", ""), keyboard_type=ft.KeyboardType.PHONE)
        emergencia = ft.TextField(label="Número de emergencias", value=p.get("numeroEmergencia") or NUMERO_EMERGENCIA)

        async def guardar(_):
            par = ((contacto_nombre.value or "").strip(), (contacto_telefono.value or "").strip())
            cambios = {"nombre": (nombre.value or "").strip() or p["nombre"], "telefono": (telefono.value or "").strip(),
                       "foto": datos["foto"], "contactoPrincipal": {"nombre": par[0], "telefono": par[1]} if all(par) else None,
                       "numeroEmergencia": (emergencia.value or "").strip() or NUMERO_EMERGENCIA}
            await accion(memoria.actualizar_paciente, p["id"], cambios, mensaje="Datos guardados ✔", volver_a="/")

        return vista("/datos", [
            campo_foto(datos, p["nombre"]), nombre, telefono,
            texto("El contacto principal recibe la llamada del botón «Necesito ayuda».", 13, color=C["suave"]),
            contacto_nombre, contacto_telefono, emergencia, botones_formulario(guardar),
        ], titulo="Datos del paciente")

    def vista_vincular() -> ft.View:
        p = estado["paciente"]
        resultado = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        async def generar(_):
            try:
                codigo = await en_hilo(memoria.crear_codigo, p["id"], p["nombre"], "dispositivo")
            except Exception as error:
                return aviso(page, str(error), C["peligro"])
            resultado.controls = [ft.Image(src=svg_qr(qr_de_vinculo(codigo), 220), width=220, height=220),
                                  texto(codigo, 34, True), texto("Vence en 24 horas.", 13, color=C["suave"])]
            resultado.update()

        controles = [
            tarjeta(texto("✔ Su celular está vinculado." if p.get("dispositivoUid") else "Su celular todavía no está vinculado.", 15, True,
                          C["exito"] if p.get("dispositivoUid") else C["aviso"])),
            tarjeta(texto("1. Instala Memoria en el celular de la persona.", 14), texto("2. Ábrela y escribe el código de 6 letras.", 14),
                    texto("3. Acepta el permiso de ubicación.", 14), titulo="Pasos"),
            boton("Generar código", generar, icono=ft.Icons.QR_CODE),
            resultado,
        ]
        if p.get("dispositivoUid"):
            controles.append(boton("Desvincular su celular", lambda e: confirmar(
                "Desvincular", "Su celular dejará de estar conectado: ya no verás su ubicación ni recibirás sus alertas. "
                               "Para conectarlo otra vez, genera un código nuevo.", "Desvincular",
                lambda: accion(memoria.desvincular_celular, p["id"], mensaje="Celular desvinculado", volver_a="/")),
                "peligro", ft.Icons.LINK_OFF))
        return vista("/vincular", controles, titulo="Celular del paciente")

    def vista_zona() -> ft.View:
        """Zona segura (su casa y un radio) y domicilio. Toca el mapa para marcar dónde está su casa."""
        p = estado["paciente"]
        zona = p.get("zonaSegura") or {}
        domicilio = p.get("domicilio") or {}
        ubicacion = p.get("ubicacion")
        casa: dict = {"lat": zona.get("lat"), "lng": zona.get("lng")}
        datos_casa = {"foto": domicilio.get("foto")}
        radio = ft.TextField(label="Radio de la zona (metros)", value=str(zona.get("radio") or RADIO_ZONA_PREDETERMINADO),
                             keyboard_type=ft.KeyboardType.NUMBER)
        activa = ft.Switch(label="Avisarme si sale de la zona", value=zona.get("activa", True))
        direccion = ft.TextField(label="Dirección de su casa", value=domicilio.get("direccion", ""), multiline=True)
        info = texto("Toca el mapa donde está su casa." if not zona else "Toca el mapa para mover su casa.", 13, color=C["suave"])
        centro = (casa["lat"], casa["lng"]) if zona else ((ubicacion["lat"], ubicacion["lng"]) if ubicacion else (21.1221, -101.6823))
        circulo = ftm.CircleLayer(circles=[])
        marcador = ftm.MarkerLayer(markers=[])

        def dibujar():
            try:
                metros = int(radio.value or 0)
            except ValueError:
                metros = 0
            if casa["lat"] is None:
                return
            punto = ftm.MapLatitudeLongitude(casa["lat"], casa["lng"])
            circulo.circles = [ftm.CircleMarker(radius=metros, coordinates=punto, use_radius_in_meter=True,
                                                color=ft.Colors.with_opacity(0.12, C["exito"]), border_color=C["exito"],
                                                border_stroke_width=3)] if metros > 0 else []
            marcador.markers = [ftm.Marker(content=ft.Icon(ft.Icons.HOME, color=C["exito"], size=36), coordinates=punto)]

        def al_tocar_mapa(e):
            casa["lat"], casa["lng"] = e.coordinates.latitude, e.coordinates.longitude
            info.value = "Listo. Revisa el círculo y toca Guardar."
            dibujar()
            page.update()

        def usar_ubicacion(_):
            if not ubicacion:
                return aviso(page, "Todavía no hay ubicación de su celular.", C["peligro"])
            casa["lat"], casa["lng"] = ubicacion["lat"], ubicacion["lng"]
            dibujar()
            page.update()

        async def guardar(_):
            if casa["lat"] is None:
                return aviso(page, "Primero toca el mapa donde está su casa.", C["peligro"])
            try:
                metros = int(radio.value or 0)
            except ValueError:
                return aviso(page, "Escribe el radio en metros, por ejemplo 300.", C["peligro"])
            lat, lng, encendida, texto_direccion = casa["lat"], casa["lng"], bool(activa.value), direccion.value or ""

            def guardar_todo():
                memoria.guardar_zona_segura(p["id"], lat, lng, metros, encendida)
                memoria.guardar_domicilio(p["id"], texto_direccion, datos_casa["foto"])

            await accion(guardar_todo, mensaje="Zona segura y domicilio guardados ✔", volver_a="/")

        radio.on_blur = lambda e: (dibujar(), page.update())
        dibujar()
        mapa = ftm.Map(initial_center=ftm.MapLatitudeLongitude(*centro), initial_zoom=15, on_tap=al_tocar_mapa, layers=[
            ftm.TileLayer(url_template="https://tile.openstreetmap.org/{z}/{x}/{y}.png", user_agent_package_name="mx.memoria.cuidador"),
            circulo, marcador, ftm.SimpleAttribution(text="© OpenStreetMap"),
        ])
        return vista("/zona", [
            info,
            ft.Container(mapa, height=320, border_radius=ft.BorderRadius.all(14), clip_behavior=ft.ClipBehavior.HARD_EDGE),
            boton("Su casa es donde está ahora", usar_ubicacion, "secundario", ft.Icons.MY_LOCATION),
            radio, activa,
            tarjeta(texto("Lo ve en «¿Dónde estoy?» de su app.", 13, color=C["suave"]), direccion,
                    texto("Foto de la fachada (opcional):", 13, color=C["suave"]), campo_foto(datos_casa, "Casa"),
                    titulo="Domicilio"),
            botones_formulario(guardar),
        ], titulo="Zona segura y domicilio")

    def vista_identificacion() -> ft.View:
        """QR para la cartera o una pulsera: quien la encuentre lo escanea con cualquier celular."""
        p = estado["paciente"]
        contenido = texto_identificacion(p)
        return vista("/identificacion", [tarjeta(
            ft.Column([
                texto("SI ME ENCUENTRAS, AYÚDAME", 18, True, C["peligro"]),
                ft.Image(src=svg_qr(contenido, 240), width=240, height=240),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            texto(contenido, 14),
            texto("Cualquier celular lo lee con la cámara, sin la app ni internet. Para imprimir la tarjeta lista para "
                  "recortar, usa la versión de computadora (Equipo y ajustes → Tarjeta de identificación).", 12, color=C["suave"]),
        )], titulo="Tarjeta de identificación")

    def vista_invitar() -> ft.View:
        p = estado["paciente"]
        rol = ft.Dropdown(label="¿A quién invitas?", value="familiar", options=[ft.DropdownOption(key=v, text=n) for v, n, _ in ROLES])
        descripcion = texto(ROLES[0][2], 13, color=C["suave"])
        resultado = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        def cambiar_rol(e):
            descripcion.value = next(d for v, _, d in ROLES if v == rol.value)
            descripcion.update()

        async def generar(_):
            try:
                codigo = await en_hilo(memoria.crear_codigo, p["id"], p["nombre"], "cuidador", rol.value)
            except Exception as error:
                return aviso(page, str(error), C["peligro"])
            invitacion = (f"Te invito a cuidar a {p['nombre']} con Memoria Cuidador. "
                          f"Crea tu cuenta y usa el código {codigo} (vence en 24 horas).")
            await portapapeles.set(invitacion)
            resultado.controls = [texto(codigo, 34, True), texto("Invitación copiada: pégala en WhatsApp.", 13, color=C["exito"])]
            resultado.update()

        rol.on_select = cambiar_rol
        return vista("/invitar", [rol, descripcion, boton("Crear código de invitación", generar, icono=ft.Icons.SEND), resultado],
                     titulo="Invitar al equipo")

    async def vista_bitacora() -> ft.View:
        pid = estado["paciente"]["id"]
        notas = await en_hilo(memoria.bitacora, pid)
        nueva = ft.TextField(label="Nueva nota", multiline=True, min_lines=2, hint_text="Hoy estuvo desorientada en la tarde…")

        async def guardar(_):
            if (nueva.value or "").strip():
                await accion(memoria.agregar_nota, pid, nueva.value, estado["perfil"].get("nombre", "Cuidador"), mensaje="Nota guardada ✔")

        return vista("/bitacora", [nueva, boton("Guardar nota", guardar, icono=ft.Icons.NOTE_ADD)] + [
            tarjeta(texto(f"{n['autor']} · {fecha_larga(desde_ms(n['ts']))}, {hora_amigable(hora_de(desde_ms(n['ts'])))}", 12, True, C["suave"]),
                    texto(n["texto"], 15))
            for n in notas
        ], titulo="Bitácora")

    # ------------------------------------------------------------ navegación

    async def arrancar():
        """Decide la primera pantalla: login, bienvenida o la principal."""
        if memoria.cuidador_con_sesion:
            try:
                await cargar_inicio()
                if estado["paciente"]:
                    await cargar_datos()
            except Exception as error:
                aviso(page, str(error), C["peligro"])
                if "sesión" in str(error).lower():  # la sesión ya no sirve: se vuelve a pedir entrar
                    memoria.cerrar_sesion()
        await mostrar_ruta()

    async def mostrar_ruta(e=None):
        ruta = page.route or "/"
        if not memoria.cuidador_con_sesion:
            pila = [vista_login()]
            if ruta == "/privacidad":
                pila.append(vista_privacidad())
            elif ruta == "/restablecer":
                pila.append(vista_restablecer())
        elif estado["aviso_pendiente"]:
            pila = [vista_aceptar_aviso()]
        elif not estado["paciente"]:
            pila = [vista_bienvenida()]
            if ruta == "/privacidad":
                pila.append(vista_privacidad())
        else:
            pila = [vista_principal()]
            partes = ruta.strip("/").split("/")
            formularios = {"familiar": vista_familiar, "qr": vista_qr, "medicamento": vista_medicamento, "evento": vista_evento}
            sencillas = {"/datos": vista_datos, "/vincular": vista_vincular, "/invitar": vista_invitar,
                         "/bienvenida": vista_bienvenida, "/zona": vista_zona, "/identificacion": vista_identificacion,
                         "/privacidad": vista_privacidad}
            if partes[0] in formularios and len(partes) == 2:
                pila.append(formularios[partes[0]](partes[1]))
            elif ruta in sencillas:
                pila.append(sencillas[ruta]())
            elif ruta == "/bitacora":
                pila.append(await vista_bitacora())
        page.views.clear()
        page.views.extend(pila)
        page.update()

    async def al_volver(e: ft.ViewPopEvent):
        page.views.remove(e.view)
        await page.push_route(page.views[-1].route)

    async def cerrar_e_ir_al_mapa(_):
        page.pop_dialog()
        await asyncio.sleep(0.4)  # que la ventana termine de cerrarse antes de cambiar de pestaña
        cambiar_pestana(1)

    async def vigilar():
        """Cada pocos segundos: ubicación, batería y alertas nuevas. Si hay una emergencia, avisa."""
        while True:
            await asyncio.sleep(SEGUNDOS_ACTUALIZACION)
            p = estado["paciente"]
            if not p or not memoria.cuidador_con_sesion or estado["aviso_pendiente"]:
                continue
            try:
                paciente, nuevas, tomas, hechos = await asyncio.gather(
                    en_hilo(memoria.leer_paciente, p["id"]), en_hilo(memoria.alertas_nuevas, p["id"], estado["desde"]),
                    en_hilo(memoria.tomas_de_hoy, p["id"]), en_hilo(memoria.hechos_de_hoy, p["id"]),
                )
            except Exception as error:
                print("No se pudo actualizar:", error)
                continue
            if estado["paciente"] is not p:
                continue  # cambiaste de paciente mientras se leía
            estado["paciente"] = paciente or p
            # Lo que marque el paciente (pastillas y actividades) se ve en pocos segundos.
            antes = {x["id"] for x in estado["datos"].get("tomas", []) + estado["datos"].get("hechos", [])}
            cambiaron_marcas = antes != {x["id"] for x in tomas + hechos}
            estado["datos"]["tomas"], estado["datos"]["hechos"] = tomas, hechos
            if nuevas:
                estado["desde"] = max(a["ts"] for a in nuevas)
                estado["datos"]["alertas"] = sorted(nuevas + estado["datos"].get("alertas", []), key=lambda a: -a["ts"])[:10]
            for alerta in nuevas:
                if not alerta.get("atendida") and alerta["id"] not in estado["avisadas"]:
                    estado["avisadas"].add(alerta["id"])
                    await vibrador.vibrate()
                    page.show_dialog(ft.AlertDialog(
                        title=texto(texto_alerta(alerta, p["nombre"]), 20, True, C["peligro"]),
                        content=texto(DETALLE_ALERTA.get(alerta.get("tipo"), ""), 15),
                        actions=[ft.TextButton("Ver en el mapa", on_click=cerrar_e_ir_al_mapa),
                                 ft.TextButton("Cerrar", on_click=lambda e: page.pop_dialog())],
                    ))
            # Si su celular no manda ubicación en un buen rato, se avisa una vez.
            actual = estado["paciente"]
            if avisos.minutos_sin_ubicacion(actual) is not None and estado["sin_ubicacion_avisada"] != actual["ubicacion"]["ts"]:
                estado["sin_ubicacion_avisada"] = actual["ubicacion"]["ts"]
                await vibrador.vibrate()
                page.show_dialog(ft.AlertDialog(
                    title=texto(f"⚠ Sin ubicación de {actual['nombre']}", 20, True, C["aviso"]),
                    content=texto(f"Su última ubicación es de {hace_cuanto(actual['ubicacion']['ts'])}. Su celular puede "
                                  "estar apagado, sin batería o sin señal.", 15),
                    actions=[ft.TextButton("Ver en el mapa", on_click=cerrar_e_ir_al_mapa),
                             ft.TextButton("Cerrar", on_click=lambda e: page.pop_dialog())],
                ))
            # Inicio y mapa se refrescan siempre; agenda y medicinas solo si cambió algo (así no se mueve la lista).
            if (page.route or "/") == "/" and (estado["pestana"] in (0, 1) or (estado["pestana"] in (2, 3) and cambiaron_marcas)):
                await mostrar_ruta()

    page.on_route_change = mostrar_ruta
    page.on_view_pop = al_volver
    await arrancar()
    page.run_task(vigilar)


if __name__ == "__main__":
    ft.run(main)
