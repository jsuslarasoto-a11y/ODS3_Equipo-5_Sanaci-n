"""App del paciente para computadora: botones enormes, letra grande y voz.

Ejecútala desde la carpeta memoria-python:
    python -m escritorio.paciente
"""

import tkinter as tk
from datetime import datetime

from memoria.api import Memoria
from memoria.config import MODO_DEMO, NUMERO_EMERGENCIA
from memoria.fechas import (
    a_minutos,
    actividades_del_dia,
    desde_ms,
    dia_iso,
    dosis_del_dia,
    fecha_larga,
    hora_amigable,
    hora_de,
    hora_hablada,
    momento_del_dia,
)
from memoria.geo import url_ver_en_mapa, url_whatsapp
from memoria.privacidad import aviso_completo, resumen_paciente

from .utilidades import Tareas, Voz, abrir_url, imagen_redonda, llamar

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
    "sos_oscuro": "#8E1B1B",
}
LETRA = "Segoe UI"
SIMBOLO = {"Buenos días": "☀", "Buenas tardes": "⛅", "Buenas noches": "☾"}
DURACION_SOS_MS = 2500  # hay que mantener presionado para que un toque sin querer no avise


def describir(familiar: dict) -> str:
    """'Se llama Ana. Es tu hija. Tiene 45 años. …' para leerlo en voz alta."""
    partes = [f"Se llama {familiar['nombre']}."]
    if familiar.get("parentesco"):
        partes.append(f"Es tu {familiar['parentesco'].lower()}.")
    if familiar.get("edad"):
        partes.append(f"Tiene {familiar['edad']} años.")
    if familiar.get("notas"):
        partes.append(familiar["notas"])
    return " ".join(partes)


class Desplazable(tk.Frame):
    """Marco con barra de desplazamiento, para listas que no caben en la ventana."""

    def __init__(self, padre, fondo):
        super().__init__(padre, bg=fondo)
        lienzo = tk.Canvas(self, bg=fondo, highlightthickness=0)
        barra = tk.Scrollbar(self, orient="vertical", command=lienzo.yview)
        self.interior = tk.Frame(lienzo, bg=fondo)
        self.interior.bind("<Configure>", lambda e: lienzo.configure(scrollregion=lienzo.bbox("all")))
        ventana = lienzo.create_window((0, 0), window=self.interior, anchor="nw")
        lienzo.bind("<Configure>", lambda e: lienzo.itemconfigure(ventana, width=e.width))
        lienzo.configure(yscrollcommand=barra.set)
        lienzo.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        # La rueda del mouse solo mueve esta lista mientras el puntero está encima.
        rueda = lambda e: lienzo.yview_scroll(int(-e.delta / 120), "units")  # noqa: E731
        lienzo.bind("<Enter>", lambda e: lienzo.bind_all("<MouseWheel>", rueda))
        lienzo.bind("<Leave>", lambda e: lienzo.unbind_all("<MouseWheel>"))


class AppPaciente(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Memoria")
        self.geometry("560x900")
        self.minsize(480, 720)
        self.configure(bg=C["fondo"])

        self.memoria = Memoria("paciente")
        self.tareas = Tareas(self)
        self.voz = Voz()
        self.paciente: dict | None = None
        self.historial: list = []
        self.actual = None
        self.imagenes: list = []  # tkinter borra las imágenes que nadie guarda
        self.avisados: set[str] = set()  # recordatorios ya mostrados

        self.contenido = tk.Frame(self, bg=C["fondo"])
        self.contenido.pack(fill="both", expand=True, padx=16, pady=12)
        self.arrancar()
        self.after(5_000, self.revisar_recordatorios)

    def destroy(self):
        # Cancela lo programado con after() (reloj, recordatorios) para que no corra con la ventana cerrada.
        for pendiente in self.tk.call("after", "info"):
            self.after_cancel(pendiente)
        super().destroy()

    # ------------------------------------------------------------ navegación

    def arrancar(self):
        self.historial.clear()
        if not self.memoria.paciente_id:
            self.mostrar(self.pantalla_vincular, guardar=False)
            return

        def listo(paciente):
            self.paciente = paciente
            self.mostrar(self.pantalla_inicio if paciente else self.pantalla_sin_vinculo, guardar=False)

        self.tareas.lanzar(lambda: self.memoria.leer_paciente(self.memoria.paciente_id), listo)

    def mostrar(self, pantalla, *argumentos, guardar=True):
        if guardar and self.actual:
            self.historial.append(self.actual)
        self.actual = (pantalla, argumentos)
        for hijo in self.contenido.winfo_children():
            hijo.destroy()
        self.imagenes.clear()
        pantalla(*argumentos)

    def volver(self):
        if self.historial:
            pantalla, argumentos = self.historial.pop()
            self.actual = None
            self.mostrar(pantalla, *argumentos, guardar=False)
        else:
            self.mostrar(self.pantalla_inicio, guardar=False)

    # ---------------------------------------------------- piezas de pantalla

    def texto(self, padre, texto, tamano=22, negrita=False, color=None, **opciones):
        etiqueta = tk.Label(
            padre, text=texto, font=(LETRA, tamano, "bold" if negrita else "normal"),
            fg=color or C["texto"], bg=padre["bg"], wraplength=opciones.pop("ancho", 480),
            justify=opciones.pop("justify", "left"), **opciones,
        )
        return etiqueta

    def tarjeta(self, padre, color_borde=None):
        return tk.Frame(
            padre, bg=C["tarjeta"], padx=18, pady=14,
            highlightthickness=4 if color_borde else 2,
            highlightbackground=color_borde or C["borde"],
        )

    def boton(self, padre, texto, color, accion, contorno=False, tamano=22):
        """Botón grande. Con contorno=True es blanco con borde de color (acción secundaria)."""
        # En Windows el borde de un tk.Button no se ve, así que se dibuja con un marco de color.
        marco = tk.Frame(padre, bg=color) if contorno else None
        boton = tk.Button(
            marco or padre, text=texto, command=accion, font=(LETRA, tamano, "bold"),
            bg=C["tarjeta"] if contorno else color, fg=color if contorno else "white",
            activebackground=color, activeforeground="white", relief="flat", bd=0,
            cursor="hand2", padx=16, pady=14, wraplength=440,
        )
        if marco:
            boton.pack(fill="both", expand=True, padx=3, pady=3)
            return marco
        return boton

    def encabezado(self, titulo: str | None = None, volver=True):
        if volver:
            tk.Button(
                self.contenido, text="←  Volver", command=self.volver, font=(LETRA, 20, "bold"),
                bg=C["tarjeta"], fg=C["texto"], relief="flat", bd=0, highlightthickness=2,
                highlightbackground=C["borde"], padx=16, pady=8, cursor="hand2",
            ).pack(anchor="w", pady=(0, 10))
        if titulo:
            self.texto(self.contenido, titulo, 32, True).pack(anchor="w", pady=(0, 10))

    def cargando(self):
        etiqueta = self.texto(self.contenido, "Un momento…", 22, color=C["suave"])
        etiqueta.pack(pady=30)
        return etiqueta

    # ------------------------------------------------------------- pantallas

    def pantalla_vincular(self):
        self.encabezado("Bienvenido a Memoria", volver=False)
        tarjeta = self.tarjeta(self.contenido)
        tarjeta.pack(fill="x", pady=8)
        self.texto(tarjeta, "Este paso lo hace un familiar:", 20, True).pack(anchor="w")
        self.texto(tarjeta, "1. En Memoria Cuidador, entra a Más → Celular del paciente.", 18).pack(anchor="w", pady=4)
        self.texto(tarjeta, "2. Escribe aquí las 6 letras del código.", 18).pack(anchor="w")

        codigo = tk.StringVar()
        campo = tk.Entry(
            self.contenido, textvariable=codigo, font=(LETRA, 40, "bold"), justify="center",
            width=8, relief="flat", highlightthickness=3, highlightbackground=C["borde"],
        )
        campo.pack(pady=20)
        campo.focus_set()
        error = self.texto(self.contenido, "", 18, True, C["sos"])
        error.pack()

        def vincular():
            error.config(text="Vinculando…", fg=C["suave"])
            texto_codigo = codigo.get()  # se lee aquí, en el hilo de la ventana
            self.tareas.lanzar(
                lambda: self.memoria.vincular_dispositivo(texto_codigo),
                lambda _pid: self.arrancar(),
                lambda e: error.config(text=str(e), fg=C["sos"]),
            )

        self.boton(self.contenido, "Vincular", C["familia"], vincular).pack(fill="x", pady=10)
        campo.bind("<Return>", lambda e: vincular())
        self.texto(self.contenido, "Al vincular, el familiar acepta el aviso de privacidad en nombre de la persona.",
                   15, color=C["suave"]).pack(anchor="w", pady=(6, 0))
        self.boton(self.contenido, "Leer el aviso de privacidad", C["suave"], lambda: self.mostrar(self.pantalla_privacidad),
                   contorno=True, tamano=16).pack(fill="x", pady=4)

    def pantalla_sin_vinculo(self):
        self.encabezado(volver=False)
        tarjeta = self.tarjeta(self.contenido)
        tarjeta.pack(fill="x", pady=60)
        self.texto(tarjeta, "Este equipo ya no está conectado con la familia.", 26, True, justify="center").pack()

        def reconectar():
            self.memoria.desvincular_dispositivo()
            self.arrancar()

        self.boton(tarjeta, "Conectar otra vez", C["familia"], reconectar).pack(fill="x", pady=(16, 0))

    def pantalla_inicio(self):
        if MODO_DEMO:
            tk.Label(
                self.contenido, text="Modo demostración: datos de ejemplo guardados solo en esta computadora.",
                font=(LETRA, 11), bg="#FFF4C2", fg="#5B4300", wraplength=500, padx=8, pady=6,
            ).pack(fill="x", pady=(0, 10))
        nombre = self.paciente["nombre"]

        # Fecha y hora siempre visibles: ayudan a ubicarse en el tiempo. Un toque las lee en
        # voz alta; mantenerla presionada 3 segundos abre los ajustes (para el cuidador).
        cabecera = self.tarjeta(self.contenido)
        cabecera.pack(fill="x", pady=(0, 14))
        saludo = self.texto(cabecera, "", 22, color=C["suave"])
        fecha = self.texto(cabecera, "", 30, True)
        hora = self.texto(cabecera, "", 26, True)
        for etiqueta in (saludo, fecha, hora):
            etiqueta.pack(anchor="w")
        self.texto(cabecera, "🔊 Toca para escuchar", 14, color=C["suave"]).pack(anchor="w", pady=(4, 0))

        def actualizar_reloj():
            if not fecha.winfo_exists():
                return
            ahora = datetime.now()
            texto_saludo, _ = momento_del_dia(ahora)
            saludo.config(text=f"{SIMBOLO[texto_saludo]}  {texto_saludo}, {nombre}")
            fecha.config(text=fecha_larga(ahora))
            hora.config(text=hora_amigable(hora_de(ahora)))
            self.after(15_000, actualizar_reloj)

        actualizar_reloj()
        espera = {}

        def presionar(_):
            espera["id"] = self.after(3000, lambda: self.mostrar(self.pantalla_ajustes))

        def soltar(_):
            if espera.get("id"):
                self.after_cancel(espera.pop("id"))
                ahora = datetime.now()
                texto_saludo, _ = momento_del_dia(ahora)
                self.voz.decir(f"{texto_saludo}, {nombre}. Hoy es {fecha_larga(ahora)}. {hora_hablada(ahora)}.")

        for elemento in (cabecera, *cabecera.winfo_children()):
            elemento.bind("<ButtonPress-1>", presionar)
            elemento.bind("<ButtonRelease-1>", soltar)

        cuadricula = tk.Frame(self.contenido, bg=C["fondo"])
        cuadricula.pack(fill="both", expand=True)
        cuadricula.columnconfigure((0, 1), weight=1, uniform="col")
        cuadricula.rowconfigure((0, 1), weight=1, uniform="fila")
        pid = self.memoria.paciente_id
        botones = [
            ("👪\nMi familia", C["familia"], lambda: self.mostrar(self.pantalla_familia)),
            ("💊\nMis pastillas", C["pastillas"], lambda: self.mostrar(self.pantalla_pastillas)),
            ("📅\nMi día", C["dia"], lambda: self.mostrar(self.pantalla_mi_dia)),
        ]
        contacto = self.paciente.get("contactoPrincipal")
        if contacto and contacto.get("telefono"):
            botones.append((f"☎\nLlamar a {contacto['nombre']}", C["llamar"], lambda: llamar(contacto["telefono"])))
        for i, (texto, color, accion) in enumerate(botones):
            boton = self.boton(cuadricula, texto, color, accion, tamano=24)
            boton.grid(row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)
            if i == 1:
                boton_pastillas = boton

        def contar_pendientes(datos):
            medicamentos, tomas = datos
            pendientes = sum(1 for d in dosis_del_dia(medicamentos, tomas) if d["estado"] in ("toca", "olvidada"))
            if pendientes and boton_pastillas.winfo_exists():
                boton_pastillas.config(text=f"💊\nMis pastillas\n({pendientes} por tomar)")

        self.tareas.lanzar(lambda: (self.memoria.medicamentos(pid), self.memoria.tomas_de_hoy(pid)), contar_pendientes)
        self.boton(self.contenido, "📍  ¿Dónde estoy?", C["donde"], lambda: self.mostrar(self.pantalla_donde),
                   tamano=22).pack(fill="x", pady=(12, 0))
        self.boton_sos(self.contenido).pack(fill="x", pady=(14, 0))

    def boton_sos(self, padre) -> tk.Canvas:
        """Botón "Necesito ayuda": se llena de rojo oscuro mientras se mantiene presionado."""
        lienzo = tk.Canvas(padre, height=110, bg=C["sos"], highlightthickness=0, cursor="hand2")
        relleno = lienzo.create_rectangle(0, 0, 0, 110, fill=C["sos_oscuro"], width=0)
        titulo = lienzo.create_text(30, 40, text="Necesito ayuda", anchor="w", fill="white", font=(LETRA, 30, "bold"))
        lienzo.create_text(30, 82, text="Mantén presionado", anchor="w", fill="#FFE3E3", font=(LETRA, 17, "bold"))
        estado = {"inicio": None, "id": None}

        def avanzar():
            transcurrido = (datetime.now() - estado["inicio"]).total_seconds() * 1000
            ancho = lienzo.winfo_width() * min(1, transcurrido / DURACION_SOS_MS)
            lienzo.coords(relleno, 0, 0, ancho, 110)
            if transcurrido >= DURACION_SOS_MS:
                estado["inicio"] = None
                self.mostrar(self.pantalla_ayuda)
            else:
                estado["id"] = self.after(30, avanzar)

        def presionar(_):
            estado["inicio"] = datetime.now()
            lienzo.itemconfigure(titulo, text="Sigue presionando…")
            avanzar()

        def soltar(_):
            if estado["id"] and lienzo.winfo_exists():
                self.after_cancel(estado["id"])
                lienzo.coords(relleno, 0, 0, 0, 110)
                lienzo.itemconfigure(titulo, text="Necesito ayuda")

        lienzo.bind("<ButtonPress-1>", presionar)
        lienzo.bind("<ButtonRelease-1>", soltar)
        return lienzo

    def pantalla_familia(self):
        self.encabezado("Mi familia")
        aviso = self.cargando()

        def dibujar(familiares):
            aviso.destroy()
            if not familiares:
                self.texto(self.contenido, "Tu familia todavía no ha agregado fotos.", 22, color=C["suave"]).pack(pady=20)
                return
            lista = Desplazable(self.contenido, C["fondo"])
            lista.pack(fill="both", expand=True)
            lista.interior.columnconfigure((0, 1), weight=1, uniform="col")
            for i, familiar in enumerate(familiares):
                tarjeta = self.tarjeta(lista.interior)
                tarjeta.grid(row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)
                foto = imagen_redonda(familiar.get("foto"), familiar["nombre"], 150, cuadrada=True)
                self.imagenes.append(foto)
                elementos = [
                    tk.Label(tarjeta, image=foto, bg=C["tarjeta"]),
                    self.texto(tarjeta, familiar["nombre"], 24, True, justify="center"),
                    self.texto(tarjeta, familiar.get("parentesco", ""), 18, color=C["suave"], justify="center"),
                ]
                for elemento in (tarjeta, *elementos):
                    elemento.configure(cursor="hand2")
                    elemento.bind("<Button-1>", lambda e, f=familiar: self.mostrar(self.pantalla_ficha, f))
                for elemento in elementos:
                    elemento.pack()

        self.tareas.lanzar(lambda: self.memoria.familiares(self.memoria.paciente_id), dibujar)

    def pantalla_ficha(self, familiar: dict):
        """Ficha de un familiar: foto grande y quién es, leído en voz alta."""
        self.encabezado()
        foto = imagen_redonda(familiar.get("foto"), familiar["nombre"], 240, cuadrada=True)
        self.imagenes.append(foto)
        tk.Label(self.contenido, image=foto, bg=C["fondo"]).pack()
        self.texto(self.contenido, "Se llama", 20, color=C["suave"]).pack()
        self.texto(self.contenido, familiar["nombre"], 44, True).pack()
        if familiar.get("parentesco"):
            self.texto(self.contenido, f"Es tu {familiar['parentesco'].lower()}", 28, True, C["familia"]).pack()
        if familiar.get("edad"):
            self.texto(self.contenido, f"Tiene {familiar['edad']} años", 22).pack()
        if familiar.get("notas"):
            tarjeta = self.tarjeta(self.contenido)
            tarjeta.pack(fill="x", pady=10)
            self.texto(tarjeta, familiar["notas"], 20).pack(anchor="w")
        descripcion = describir(familiar)
        self.boton(self.contenido, "🔊  Escuchar otra vez", C["familia"], lambda: self.voz.decir(descripcion), contorno=True).pack(fill="x", pady=6)
        if familiar.get("telefono"):
            self.boton(self.contenido, f"☎  Llamar a {familiar['nombre']}", C["llamar"], lambda: llamar(familiar["telefono"])).pack(fill="x", pady=6)
        self.voz.decir(descripcion)

    def pantalla_pastillas(self):
        self.encabezado("Mis pastillas")
        aviso = self.cargando()
        pid = self.memoria.paciente_id

        def tomar(dosis):
            def listo(_):
                self.voz.decir("Muy bien. Ya quedó anotado.")
                self.mostrar(self.pantalla_pastillas, guardar=False)

            self.tareas.lanzar(lambda: self.memoria.registrar_toma(pid, dosis["medicamento"]["id"], dosis["hora"]), listo)

        def dibujar(datos):
            aviso.destroy()
            dosis = dosis_del_dia(*datos)
            por_tomar = [d for d in dosis if d["estado"] in ("toca", "olvidada")]
            if por_tomar:
                self.voz.decir("Te toca tomar " + " y ".join(d["medicamento"]["nombre"] for d in por_tomar) + ".")
            else:
                self.voz.decir("No tienes pastillas pendientes ahora.")
                tarjeta = self.tarjeta(self.contenido, C["llamar"])
                tarjeta.pack(fill="x", pady=(0, 10))
                self.texto(tarjeta, "✔ No tienes pastillas pendientes ahora.", 22, True, C["llamar"]).pack(anchor="w")
            lista = Desplazable(self.contenido, C["fondo"])
            lista.pack(fill="both", expand=True)
            for d in dosis:
                resaltar = d["estado"] in ("toca", "olvidada")
                tarjeta = self.tarjeta(lista.interior, C["pastillas"] if resaltar else None)
                tarjeta.pack(fill="x", pady=6, padx=2)
                med = d["medicamento"]
                ancho = 480
                if med.get("foto"):  # la foto de la pastilla ayuda a reconocerla
                    foto = imagen_redonda(med["foto"], med["nombre"], 100, cuadrada=True)
                    self.imagenes.append(foto)
                    tk.Label(tarjeta, image=foto, bg=C["tarjeta"]).pack(side="left", anchor="n", padx=(0, 14))
                    ancho = 360
                info = tk.Frame(tarjeta, bg=C["tarjeta"])
                info.pack(side="left", fill="x", expand=True)
                self.texto(info, f"💊 {med['nombre']}", 26, True, ancho=ancho).pack(anchor="w")
                self.texto(info, f"{med['dosis']} · {hora_amigable(d['hora'])}", 20, color=C["suave"], ancho=ancho).pack(anchor="w")
                if med.get("indicaciones"):
                    self.texto(info, med["indicaciones"], 18, color=C["suave"], ancho=ancho).pack(anchor="w")
                if d["estado"] == "tomada":
                    cuando = hora_amigable(hora_de(desde_ms(d["toma"]["tomadaEn"])))
                    self.texto(info, f"✔ Ya la tomaste ({cuando})", 20, True, C["llamar"], ancho=ancho).pack(anchor="w", pady=(6, 0))
                elif d["estado"] == "pendiente":
                    self.texto(info, "Todavía no es hora", 20, True, C["suave"]).pack(anchor="w", pady=(6, 0))
                else:
                    if d["estado"] == "olvidada":
                        self.texto(info, "Ya pasó la hora", 20, True, C["dia"]).pack(anchor="w", pady=(6, 0))
                    self.boton(info, "✔  Ya me la tomé", C["llamar"], lambda d=d: tomar(d)).pack(fill="x", pady=(8, 0))
            if not dosis:
                self.texto(self.contenido, "Tu familia todavía no ha anotado medicinas.", 20, color=C["suave"]).pack()

        self.tareas.lanzar(lambda: (self.memoria.medicamentos(pid), self.memoria.tomas_de_hoy(pid)), dibujar)

    def pantalla_mi_dia(self):
        """La agenda de hoy. Cuando llega la hora de algo (comer, cenar…) aparece «Ya lo hice» para
        marcarlo. Desmarcar solo lo puede hacer la familia, desde su app."""
        self.encabezado("Mi día")
        self.texto(self.contenido, fecha_larga(), 24, True, C["suave"]).pack(anchor="w")
        aviso = self.cargando()
        pid = self.memoria.paciente_id

        def hecho(actividad):
            def listo(_):
                self.voz.decir("Muy bien. Ya quedó anotado.")
                self.mostrar(self.pantalla_mi_dia, guardar=False)

            self.tareas.lanzar(lambda: self.memoria.marcar_hecho(pid, actividad["evento"]["id"]), listo)

        def dibujar(datos):
            aviso.destroy()
            actividades = actividades_del_dia(*datos)
            siguiente = next((a for a in actividades if a["estado"] in ("ahora", "pendiente")), None)
            self.voz.decir(
                f"Lo que sigue: {siguiente['evento']['titulo']}, a las {hora_amigable(siguiente['evento']['hora'])}."
                if siguiente else "Ya terminaron las actividades de hoy."
            )
            if not actividades:
                self.texto(self.contenido, "Hoy no hay actividades anotadas.", 22, color=C["suave"]).pack(pady=20)
                return
            lista = Desplazable(self.contenido, C["fondo"])
            lista.pack(fill="both", expand=True)
            for actividad in actividades:
                evento, estado = actividad["evento"], actividad["estado"]
                es_siguiente = actividad is siguiente
                tarjeta = self.tarjeta(lista.interior, C["dia"] if es_siguiente else None)
                tarjeta.pack(fill="x", pady=6, padx=2)
                if es_siguiente:
                    self.texto(tarjeta, "LO QUE SIGUE", 16, True, C["dia"]).pack(anchor="w")
                self.texto(tarjeta, hora_amigable(evento["hora"]), 20, True, C["suave"]).pack(anchor="w")
                color = C["suave"] if estado == "hecha" else C["texto"]
                self.texto(tarjeta, f"{'✔ ' if estado == 'hecha' else ''}{evento['titulo']}", 26, True, color).pack(anchor="w")
                if evento.get("notas"):
                    self.texto(tarjeta, evento["notas"], 18, color=C["suave"]).pack(anchor="w")
                if estado == "hecha":
                    cuando = hora_amigable(hora_de(desde_ms(actividad["hecho"]["hechoEn"])))
                    self.texto(tarjeta, f"Ya lo hiciste ({cuando})", 18, True, C["llamar"]).pack(anchor="w", pady=(4, 0))
                elif estado in ("ahora", "paso"):
                    self.boton(tarjeta, "✔  Ya lo hice", C["llamar"], lambda a=actividad: hecho(a), tamano=20).pack(fill="x", pady=(8, 0))

        self.tareas.lanzar(lambda: (self.memoria.agenda(pid), self.memoria.hechos_de_hoy(pid)), dibujar)

    def pantalla_donde(self):
        """¿Dónde estoy?: la dirección y la foto de su casa, y a quién llamar si no sabe dónde está."""
        self.encabezado("¿Dónde estoy?")
        aviso = self.cargando()

        def dibujar(paciente):
            aviso.destroy()
            self.paciente = paciente or self.paciente
            domicilio = self.paciente.get("domicilio") or {}
            contacto = self.paciente.get("contactoPrincipal") or {}
            if domicilio.get("foto"):
                foto = imagen_redonda(domicilio["foto"], "Casa", 260, cuadrada=True)
                self.imagenes.append(foto)
                tk.Label(self.contenido, image=foto, bg=C["fondo"]).pack(pady=(0, 8))
            tarjeta = self.tarjeta(self.contenido, C["donde"])
            tarjeta.pack(fill="x", pady=6)
            if domicilio.get("direccion"):
                self.texto(tarjeta, "Tu casa está en:", 20, color=C["suave"]).pack(anchor="w")
                self.texto(tarjeta, domicilio["direccion"], 26, True).pack(anchor="w")
                frase = f"Tu casa está en {domicilio['direccion']}."
            else:
                self.texto(tarjeta, "Tu familia todavía no ha anotado tu dirección.", 22).pack(anchor="w")
                frase = ""
            self.texto(self.contenido, "Si no sabes dónde estás, quédate tranquilo. Llama a tu familia:", 20,
                       color=C["suave"]).pack(anchor="w", pady=(10, 4))
            if contacto.get("telefono"):
                self.boton(self.contenido, f"☎  Llamar a {contacto['nombre']}", C["llamar"],
                           lambda: llamar(contacto["telefono"])).pack(fill="x", pady=6)
                frase += f" Si no sabes dónde estás, llama a {contacto['nombre']}."
            self.boton(self.contenido, "🔊  Escuchar", C["donde"], lambda: self.voz.decir(frase), contorno=True).pack(fill="x", pady=6)
            self.voz.decir(frase)

        self.tareas.lanzar(lambda: self.memoria.leer_paciente(self.memoria.paciente_id), dibujar)

    def pantalla_privacidad(self):
        self.encabezado("Aviso de privacidad")
        tarjeta = self.tarjeta(self.contenido)
        tarjeta.pack(fill="x", pady=6)
        for frase in resumen_paciente():
            self.texto(tarjeta, f"• {frase}", 19).pack(anchor="w", pady=2)
        lista = Desplazable(self.contenido, C["fondo"])
        lista.pack(fill="both", expand=True, pady=(8, 0))
        for titulo, parrafo in aviso_completo():
            self.texto(lista.interior, titulo, 15, True, C["familia"]).pack(anchor="w", pady=(8, 0))
            self.texto(lista.interior, parrafo, 13, color=C["suave"]).pack(anchor="w")

    def pantalla_ayuda(self):
        """Se abre al completar el botón de emergencia: avisa a la familia y muestra a quién llamar."""
        tarjeta = self.tarjeta(self.contenido, C["llamar"])
        tarjeta.pack(fill="x", pady=(10, 14))
        estado = self.texto(tarjeta, "Avisando a tu familia…", 30, True, justify="center")
        estado.pack()
        self.texto(tarjeta, "Quédate donde estás. Ya vienen a ayudarte.", 22, color=C["suave"], justify="center").pack(pady=(8, 0))
        self.voz.decir("No te preocupes. Estoy avisando a tu familia.")

        def avisado(_):
            if estado.winfo_exists():
                estado.config(text="✔ Tu familia ya sabe que necesitas ayuda", fg=C["llamar"])
            self.voz.decir("Tu familia ya sabe que necesitas ayuda.")

        def fallo(_error):
            if estado.winfo_exists():
                estado.config(text="No se pudo avisar por internet. Llama por teléfono.", fg=C["sos"])
            self.voz.decir("No pude avisar por internet. Llama por teléfono.")

        self.tareas.lanzar(
            lambda: self.memoria.pedir_ayuda(self.memoria.paciente_id, self.paciente), avisado, fallo
        )
        contacto = self.paciente.get("contactoPrincipal")
        if contacto and contacto.get("telefono"):
            self.boton(self.contenido, f"☎  Llamar a {contacto['nombre']}\n{contacto['telefono']}", C["llamar"],
                       lambda: llamar(contacto["telefono"])).pack(fill="x", pady=6)
            # Además de la alerta, un mensaje de WhatsApp ya escrito (con la última ubicación, si hay).
            mensaje = f"Soy {self.paciente['nombre']}. Necesito ayuda."
            ubicacion = self.paciente.get("ubicacion")
            if ubicacion:
                mensaje += f" Mi última ubicación: {url_ver_en_mapa(ubicacion['lat'], ubicacion['lng'])}"
            self.boton(self.contenido, f"💬  Mandar mensaje a {contacto['nombre']}", C["llamar"],
                       lambda: abrir_url(url_whatsapp(contacto["telefono"], mensaje)), contorno=True).pack(fill="x", pady=6)
        numero = self.paciente.get("numeroEmergencia") or NUMERO_EMERGENCIA
        self.boton(self.contenido, f"✚  Llamar al {numero}", C["sos"], lambda: llamar(numero), contorno=True).pack(fill="x", pady=6)
        self.boton(self.contenido, "⌂  Volver al inicio", C["suave"],
                   lambda: (self.historial.clear(), self.mostrar(self.pantalla_inicio, guardar=False)),
                   contorno=True).pack(fill="x", pady=6)

    def pantalla_ajustes(self):
        """Ajustes para el cuidador (se abren manteniendo presionada la fecha 3 segundos)."""
        self.encabezado("Ajustes")
        tarjeta = self.tarjeta(self.contenido)
        tarjeta.pack(fill="x", pady=6)
        self.texto(tarjeta, "Equipo de", 18, color=C["suave"]).pack(anchor="w")
        self.texto(tarjeta, self.paciente["nombre"], 28, True).pack(anchor="w")
        if MODO_DEMO:
            self.texto(tarjeta, "Modo demostración", 18, color=C["suave"]).pack(anchor="w")
        nota = self.tarjeta(self.contenido)
        nota.pack(fill="x", pady=6)
        self.texto(
            nota,
            "La ubicación la comparte la app del celular. En la computadora funcionan la familia, "
            "las pastillas, la agenda y el botón de ayuda.",
            17,
        ).pack(anchor="w")
        self.boton(self.contenido, "🔊  Probar la voz", C["familia"],
                   lambda: self.voz.decir("Hola. Así se escucha Memoria."), contorno=True).pack(fill="x", pady=6)
        self.boton(self.contenido, "Aviso de privacidad", C["familia"], lambda: self.mostrar(self.pantalla_privacidad),
                   contorno=True).pack(fill="x", pady=6)

        def desvincular():
            from tkinter import messagebox

            if messagebox.askyesno("Desvincular", "Este equipo dejará de mostrar los datos del paciente. ¿Continuar?"):
                self.memoria.desvincular_dispositivo()
                self.arrancar()

        if not MODO_DEMO:
            self.boton(self.contenido, "Desvincular este equipo", C["sos"], desvincular, contorno=True).pack(fill="x", pady=6)

    # ----------------------------------------------------------- recordatorios

    def revisar_recordatorios(self):
        """Cada 30 s revisa si toca una pastilla o empieza una actividad, y lo avisa en grande.

        Cada lectura es una petición al servidor, así que medicinas y agenda se vuelven a leer cada
        5 minutos, y las tomas y actividades hechas cada vez.
        """
        self.after(30_000, self.revisar_recordatorios)
        pid = self.memoria.paciente_id
        if not pid or not self.paciente:
            return
        cache = getattr(self, "_cache_recordatorios", None)
        renovar = not cache or (datetime.now() - cache["leido"]).total_seconds() > 300

        def leer():
            if renovar:
                self._cache_recordatorios = {
                    "medicamentos": self.memoria.medicamentos(pid),
                    "agenda": self.memoria.agenda(pid),
                    "leido": datetime.now(),
                }
            return self.memoria.tomas_de_hoy(pid), self.memoria.hechos_de_hoy(pid)

        self.tareas.lanzar(leer, self._avisar_si_toca, lambda e: print("No se pudieron revisar los recordatorios:", e))

    def _avisar_si_toca(self, marcados):
        tomas, hechos = marcados
        medicamentos = self._cache_recordatorios["medicamentos"]
        eventos = self._cache_recordatorios["agenda"]
        pid = self.memoria.paciente_id
        hoy = dia_iso()
        for d in dosis_del_dia(medicamentos, tomas):
            clave = f"{hoy}-{d['medicamento']['id']}-{d['hora']}"
            if d["estado"] == "toca" and clave not in self.avisados:
                self.avisados.add(clave)
                self.aviso_grande(
                    "💊 Hora de tu pastilla",
                    f"{d['medicamento']['nombre']}: {d['medicamento']['dosis']}",
                    lambda d=d: self.tareas.lanzar(lambda: self.memoria.registrar_toma(pid, d["medicamento"]["id"], d["hora"])),
                    "✔  Ya me la tomé",
                    d["medicamento"].get("foto"),
                )
        minutos_ahora = datetime.now().hour * 60 + datetime.now().minute
        for actividad in actividades_del_dia(eventos, hechos):
            evento = actividad["evento"]
            clave = f"{hoy}-{evento['id']}"
            # Se avisa en los primeros 5 minutos de la actividad, si nadie la ha marcado.
            if actividad["estado"] != "hecha" and 0 <= minutos_ahora - a_minutos(evento["hora"]) <= 5 and clave not in self.avisados:
                self.avisados.add(clave)
                self.aviso_grande(
                    "📅 Es la hora", f"{evento['titulo']} ({hora_amigable(evento['hora'])})",
                    lambda e=evento: self.tareas.lanzar(lambda: self.memoria.marcar_hecho(pid, e["id"])),
                    "✔  Ya lo hice",
                )

    def aviso_grande(self, titulo: str, texto: str, al_marcar=None, texto_marcar="✔  Ya me la tomé", foto=None):
        ventana = tk.Toplevel(self, bg=C["fondo"], padx=24, pady=24)
        ventana.title("Memoria")
        ventana.attributes("-topmost", True)
        ventana.geometry(f"+{self.winfo_x() + 30}+{self.winfo_y() + 200}")
        self.bell()
        self.voz.decir(f"{titulo}. {texto}")
        self.texto(ventana, titulo, 30, True).pack(anchor="w")
        if foto:
            imagen = imagen_redonda(foto, "?", 160, cuadrada=True)
            ventana.imagen = imagen  # se guarda para que tkinter no la borre
            tk.Label(ventana, image=imagen, bg=C["fondo"]).pack(anchor="w", pady=(8, 0))
        self.texto(ventana, texto, 24).pack(anchor="w", pady=10)
        if al_marcar:
            def marcar():
                al_marcar()
                self.voz.decir("Muy bien. Ya quedó anotado.")
                ventana.destroy()

            self.boton(ventana, texto_marcar, C["llamar"], marcar).pack(fill="x", pady=6)
        self.boton(ventana, "Entendido", C["suave"], ventana.destroy, contorno=True).pack(fill="x", pady=6)


def main():
    AppPaciente().mainloop()


if __name__ == "__main__":
    main()
