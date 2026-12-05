"""App del cuidador para computadora: ubicación en mapa, emergencias, agenda, medicinas,
familia con QR, equipo de cuidado y bitácora.

Ejecútala desde la carpeta memoria-python:
    python -m escritorio.cuidador
"""

import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import tkintermapview

from memoria import avisos
from memoria.api import Memoria
from memoria.config import MODO_DEMO, NUMERO_EMERGENCIA, RADIO_ZONA_PREDETERMINADO, SEGUNDOS_ACTUALIZACION
from memoria.fechas import (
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
from memoria.geo import puntos_de_circulo, url_como_llegar, url_ver_en_mapa
from memoria.modelos import DETALLE_ALERTA, ICONOS_EVENTO, ROLES, nombre_rol, texto_alerta
from memoria.qr import qr_de_familiar, qr_de_vinculo
from memoria.reporte import reporte_pdf

from .utilidades import (
    Tareas,
    Voz,
    abrir_url,
    dibujar_qr,
    elegir_foto,
    imagen_redonda,
    llamar,
    mostrar_aviso_privacidad,
    mostrar_error,
    tarjeta_identificacion_para_imprimir,
    tarjeta_qr_para_imprimir,
)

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
LETRA = "Segoe UI"
PARENTESCOS = ["Hija", "Hijo", "Esposa", "Esposo", "Nieta", "Nieto", "Hermana", "Hermano",
               "Sobrina", "Sobrino", "Amiga", "Amigo", "Vecina", "Vecino", "Médico", "Cuidadora"]
CLAVE_DE_ICONO = {nombre: clave for clave, (_, nombre) in ICONOS_EVENTO.items()}
FECHA_VALIDA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# Cada cuántas vueltas del ciclo se vuelve a leer todo (el resto del tiempo solo lo nuevo).
VUELTAS_PARA_RECARGAR = 30


# ---------------------------------------------------------------------------
# Piezas de pantalla reutilizables
# ---------------------------------------------------------------------------

def tarjeta(padre, titulo: str | None = None) -> tk.Frame:
    marco = tk.Frame(padre, bg=C["tarjeta"], padx=14, pady=12, highlightthickness=1, highlightbackground=C["borde"])
    if titulo:
        tk.Label(marco, text=titulo.upper(), font=(LETRA, 9, "bold"), fg=C["suave"], bg=C["tarjeta"]).pack(anchor="w", pady=(0, 6))
    return marco


def etiqueta(padre, texto="", tamano=11, negrita=False, color=None, **opciones) -> tk.Label:
    return tk.Label(
        padre, text=texto, font=(LETRA, tamano, "bold" if negrita else "normal"),
        fg=color or C["texto"], bg=padre["bg"], justify="left", **opciones,
    )


def boton(padre, texto, accion, tipo="primario") -> tk.Button:
    colores = {
        "primario": (C["primario"], "white"),
        "exito": (C["exito"], "white"),
        "peligro": (C["peligro"], "white"),
        "secundario": ("#E6EEFA", C["primario"]),
    }
    fondo, letra = colores[tipo]
    return tk.Button(
        padre, text=texto, command=accion, font=(LETRA, 10, "bold"), bg=fondo, fg=letra,
        activebackground=fondo, activeforeground=letra, relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
    )


def campo(padre, fila: int, texto: str, ancho=34, oculto=False) -> tk.StringVar:
    """Etiqueta y caja de texto en una fila de un formulario con grid."""
    variable = tk.StringVar()
    etiqueta(padre, texto, 10, True).grid(row=fila, column=0, sticky="w", pady=4, padx=(0, 10))
    tk.Entry(padre, textvariable=variable, width=ancho, font=(LETRA, 11), relief="solid", bd=1,
             show="•" if oculto else "").grid(row=fila, column=1, sticky="we", pady=4)
    return variable


def tabla(padre, columnas: list[tuple[str, str, int]], alto=10) -> ttk.Treeview:
    """Tabla con barra de desplazamiento. columnas = [(clave, título, ancho), …]"""
    marco = tk.Frame(padre, bg=padre["bg"])
    arbol = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=alto, selectmode="browse")
    for clave, titulo, ancho in columnas:
        arbol.heading(clave, text=titulo)
        arbol.column(clave, width=ancho, anchor="w")
    barra = ttk.Scrollbar(marco, orient="vertical", command=arbol.yview)
    arbol.configure(yscrollcommand=barra.set)
    arbol.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    arbol.marco = marco
    return arbol


def llenar(arbol: ttk.Treeview, filas: list[tuple[str, tuple]]):
    """Reemplaza las filas de una tabla conservando la seleccionada. filas = [(id, valores), …]"""
    seleccion = arbol.selection()
    arbol.delete(*arbol.get_children())
    for iid, valores in filas:
        arbol.insert("", "end", iid=iid, values=valores)
    if seleccion and arbol.exists(seleccion[0]):
        arbol.selection_set(seleccion[0])


class AppCuidador(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Memoria Cuidador")
        self.geometry("1200x820")
        self.minsize(1000, 700)
        self.configure(bg=C["fondo"])
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure(".", font=(LETRA, 10))
        estilo.configure("Treeview", rowheight=28, font=(LETRA, 10))
        estilo.configure("Treeview.Heading", font=(LETRA, 10, "bold"))
        estilo.configure("TNotebook.Tab", padding=(16, 8), font=(LETRA, 11, "bold"))

        self.memoria = Memoria("cuidador")
        self.tareas = Tareas(self)
        self.voz = Voz()
        self.perfil: dict = {}
        self.pacientes: list[dict] = []
        self.paciente: dict | None = None
        self.datos: dict = {}
        self.imagenes: dict = {}  # tkinter borra las imágenes que nadie guarda
        self._ciclo = None

        self.contenido = tk.Frame(self, bg=C["fondo"])
        self.contenido.pack(fill="both", expand=True)
        self.arrancar()

    def destroy(self):
        # Cancela lo que esta app programó con after() (el mapa cancela lo suyo por su cuenta).
        if self._ciclo:
            self.after_cancel(self._ciclo)
        self.tareas.detener()
        super().destroy()

    # ------------------------------------------------------------- arranque

    def limpiar(self):
        if self._ciclo:
            self.after_cancel(self._ciclo)
            self._ciclo = None
        for hijo in self.contenido.winfo_children():
            hijo.destroy()

    def arrancar(self):
        self.limpiar()
        if not self.memoria.cuidador_con_sesion:
            self.pantalla_login()
            return
        etiqueta(self.contenido, "Cargando…", 14, color=C["suave"]).pack(pady=60)

        def leer():
            perfil = self.memoria.perfil()
            pacientes = self.memoria.mis_pacientes()
            return perfil, pacientes

        def listo(datos):
            self.perfil, self.pacientes = datos
            if self.memoria.aviso_pendiente(self.perfil):
                return self.pantalla_aviso()
            self.paciente = next((p for p in self.pacientes if p["id"] == self.memoria.paciente_id), None)
            if not self.paciente and self.pacientes:
                self.paciente = self.pacientes[0]
                self.memoria.elegir_paciente(self.paciente["id"])
            if self.paciente:
                self.pantalla_principal()
            else:
                self.pantalla_bienvenida()

        def fallo(error):
            # Si la sesión ya no sirve (por ejemplo, el servidor cambió), se vuelve a pedir entrar.
            mostrar_error(error)
            if "sesión" in str(error).lower():
                self.cerrar_sesion()

        self.tareas.lanzar(leer, listo, fallo)

    def pantalla_aviso(self):
        """Antes de usar la app hay que aceptar el aviso de privacidad (y otra vez si cambia)."""
        self.limpiar()
        caja = tarjeta(self.contenido)
        caja.place(relx=0.5, rely=0.45, anchor="center")
        etiqueta(caja, "Aviso de privacidad", 20, True).pack(anchor="w")
        etiqueta(caja, "Memoria guarda datos de salud y la ubicación de la persona que cuidas. Antes de continuar,\n"
                       "lee el aviso de privacidad y acéptalo.", 11, color=C["suave"]).pack(anchor="w", pady=(4, 12))

        def aceptar():
            self.tareas.lanzar(self.memoria.aceptar_aviso, lambda _: self.arrancar())

        botones = tk.Frame(caja, bg=C["tarjeta"])
        botones.pack(fill="x")
        boton(botones, "Leer y aceptar", lambda: mostrar_aviso_privacidad(self, aceptar)).pack(side="left")
        if not MODO_DEMO:
            boton(botones, "Cerrar sesión", self.cerrar_sesion, "secundario").pack(side="left", padx=8)

    def ventana_restablecer(self, correo: str):
        """Escribir el código que llegó por correo y la contraseña nueva."""
        ventana = tk.Toplevel(self, bg=C["tarjeta"], padx=20, pady=16)
        ventana.title("Crear contraseña nueva")
        ventana.transient(self)
        etiqueta(ventana, f"Escribe el código de 6 números que llegó a {correo}.", 11, True).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        codigo = campo(ventana, 1, "Código")
        nueva = campo(ventana, 2, "Contraseña nueva", oculto=True)
        aviso = etiqueta(ventana, "Si no llega, revisa la carpeta de spam.", 10, color=C["suave"], wraplength=360)
        aviso.grid(row=3, column=0, columnspan=2, pady=6)

        def cambiar():
            aviso.config(text="Un momento…", fg=C["suave"])
            datos = (correo, codigo.get(), nueva.get())
            self.tareas.lanzar(
                lambda: self.memoria.restablecer_contrasena(*datos),
                lambda _: (ventana.destroy(), self.arrancar()),
                lambda e: aviso.config(text=str(e), fg=C["peligro"]),
            )

        boton(ventana, "Guardar contraseña y entrar", cambiar).grid(row=4, column=0, columnspan=2, sticky="we")

    def pantalla_login(self):
        self.limpiar()
        caja = tarjeta(self.contenido)
        caja.place(relx=0.5, rely=0.45, anchor="center")
        etiqueta(caja, "Memoria Cuidador", 24, True).grid(row=0, column=0, columnspan=2, pady=(0, 2))
        etiqueta(caja, "Ubicación, medicinas, agenda y emergencias en un solo lugar.", 11, color=C["suave"]).grid(
            row=1, column=0, columnspan=2, pady=(0, 12))
        modo = tk.StringVar(value="entrar")
        opciones = tk.Frame(caja, bg=C["tarjeta"])
        opciones.grid(row=2, column=0, columnspan=2, pady=(0, 8))
        nombre = campo(caja, 3, "Tu nombre")
        telefono = campo(caja, 4, "Tu teléfono")
        correo = campo(caja, 5, "Correo")
        contrasena = campo(caja, 6, "Contraseña", oculto=True)
        acepta = tk.BooleanVar(value=False)
        privacidad = tk.Frame(caja, bg=C["tarjeta"])
        privacidad.grid(row=7, column=0, columnspan=2, sticky="w", pady=(4, 0))
        tk.Checkbutton(privacidad, text="Acepto el aviso de privacidad", variable=acepta, bg=C["tarjeta"],
                       font=(LETRA, 10)).pack(side="left")
        tk.Button(privacidad, text="Leerlo", command=lambda: mostrar_aviso_privacidad(self, lambda: acepta.set(True)),
                  font=(LETRA, 10, "bold underline"), fg=C["primario"], bg=C["tarjeta"], relief="flat", bd=0,
                  cursor="hand2").pack(side="left", padx=6)
        filas_registro = [w for w in caja.grid_slaves() if int(w.grid_info()["row"]) in (3, 4, 7)]
        mensaje = etiqueta(caja, "", 10, True, C["peligro"], wraplength=380)
        mensaje.grid(row=10, column=0, columnspan=2, pady=6)

        def cambiar_modo():
            for widget in filas_registro:
                if modo.get() == "registro":
                    widget.grid()
                else:
                    widget.grid_remove()
            enviar.config(text="Entrar" if modo.get() == "entrar" else "Crear cuenta")

        for valor, texto in (("entrar", "Ya tengo cuenta"), ("registro", "Crear cuenta")):
            tk.Radiobutton(opciones, text=texto, value=valor, variable=modo, command=cambiar_modo,
                           font=(LETRA, 10, "bold"), bg=C["tarjeta"], indicatoron=False, padx=12, pady=5,
                           selectcolor="#E6EEFA", relief="flat").pack(side="left", padx=4)

        def fallo(error):
            mensaje.config(text=str(error), fg=C["peligro"])

        def entrar():
            mensaje.config(text="Un momento…", fg=C["suave"])
            # Los valores se leen aquí, en el hilo de la ventana, y se pasan ya leídos al otro hilo.
            datos = (correo.get(), contrasena.get())
            if modo.get() == "entrar":
                accion = lambda: self.memoria.iniciar_sesion(*datos)  # noqa: E731
            else:
                registro = (nombre.get(), telefono.get(), *datos, acepta.get())
                accion = lambda: self.memoria.registrar_cuidador(*registro)  # noqa: E731
            self.tareas.lanzar(accion, lambda _: self.arrancar(), fallo)

        def recuperar():
            direccion = correo.get().strip()
            mensaje.config(text="Un momento…", fg=C["suave"])

            def enviado(_):
                mensaje.config(text=f"Te mandamos un código a {direccion}.", fg=C["exito"])
                self.ventana_restablecer(direccion)

            self.tareas.lanzar(lambda: self.memoria.recuperar_contrasena(direccion), enviado, fallo)

        enviar = boton(caja, "Entrar", entrar)
        enviar.grid(row=8, column=0, columnspan=2, sticky="we", pady=4)
        tk.Button(caja, text="¿Olvidaste tu contraseña?", command=recuperar, font=(LETRA, 10, "bold underline"),
                  fg=C["primario"], bg=C["tarjeta"], relief="flat", bd=0, cursor="hand2").grid(row=9, column=0, columnspan=2)
        cambiar_modo()

    def pantalla_bienvenida(self):
        """Registrar a la persona que se cuida o unirse a un equipo con un código."""
        self.limpiar()
        marco = tk.Frame(self.contenido, bg=C["fondo"])
        marco.place(relx=0.5, rely=0.45, anchor="center")
        etiqueta(marco, f"Hola, {self.perfil.get('nombre', '')}", 20, True).pack(anchor="w", pady=(0, 10))

        nueva = tarjeta(marco, "Registrar a la persona que cuido")
        nueva.pack(fill="x", pady=6)
        formulario = tk.Frame(nueva, bg=C["tarjeta"])
        formulario.pack(fill="x")
        nombre = campo(formulario, 0, "Nombre")
        telefono = campo(formulario, 1, "Su teléfono (opcional)")
        consiente = tk.BooleanVar(value=False)
        tk.Checkbutton(nueva, variable=consiente, bg=C["tarjeta"], font=(LETRA, 9), justify="left", wraplength=420,
                       text="Tengo el consentimiento de esta persona (o soy su familiar o tutor) y acepto el aviso de "
                            "privacidad en su nombre.").pack(anchor="w", pady=(6, 0))
        tk.Button(nueva, text="Leer el aviso de privacidad", command=lambda: mostrar_aviso_privacidad(self),
                  font=(LETRA, 9, "underline"), fg=C["primario"], bg=C["tarjeta"], relief="flat", bd=0,
                  cursor="hand2").pack(anchor="w")
        mensaje = etiqueta(marco, "", 10, True, C["peligro"])

        def crear():
            if not consiente.get():
                return mensaje.config(text="Marca la casilla del consentimiento para registrarla.")
            datos = (nombre.get(), telefono.get())
            self.tareas.lanzar(lambda: self.memoria.crear_paciente(*datos),
                               lambda _: self.arrancar(), lambda e: mensaje.config(text=str(e)))

        boton(nueva, "Registrar", crear).pack(anchor="e", pady=(8, 0))

        unirse = tarjeta(marco, "Me invitaron a un equipo")
        unirse.pack(fill="x", pady=6)
        formulario = tk.Frame(unirse, bg=C["tarjeta"])
        formulario.pack(fill="x")
        codigo = campo(formulario, 0, "Código de invitación")

        def usar_codigo():
            texto_codigo = codigo.get()
            self.tareas.lanzar(lambda: self.memoria.unirse_como_cuidador(texto_codigo),
                               lambda _: self.arrancar(), lambda e: mensaje.config(text=str(e)))

        boton(unirse, "Unirme", usar_codigo, "secundario").pack(anchor="e", pady=(8, 0))
        mensaje.pack(pady=6)
        if self.pacientes:
            boton(marco, "Volver", self.pantalla_principal, "secundario").pack(anchor="w")
        elif not MODO_DEMO:
            boton(marco, "Cerrar sesión", self.cerrar_sesion, "peligro").pack(anchor="w")

    def cerrar_sesion(self):
        self.memoria.cerrar_sesion()
        self.arrancar()

    # ------------------------------------------------------- pantalla principal

    def pantalla_principal(self):
        self.limpiar()
        self.editable = self.memoria.puede_editar(self.paciente)
        barra = tk.Frame(self.contenido, bg=C["primario"], padx=16, pady=10)
        barra.pack(fill="x")
        etiqueta(barra, "Memoria Cuidador", 15, True, "white").pack(side="left")
        if len(self.pacientes) > 1:
            nombres = {p["nombre"]: p["id"] for p in self.pacientes}
            elegido = tk.StringVar(value=self.paciente["nombre"])
            selector = ttk.Combobox(barra, values=list(nombres), textvariable=elegido, state="readonly", width=20)
            selector.pack(side="left", padx=16)
            selector.bind("<<ComboboxSelected>>", lambda e: (self.memoria.elegir_paciente(nombres[elegido.get()]), self.arrancar()))
        else:
            etiqueta(barra, f"  ·  {self.paciente['nombre']}", 15, False, "white").pack(side="left")
        if not MODO_DEMO:
            boton(barra, "Cerrar sesión", self.cerrar_sesion, "secundario").pack(side="right", padx=4)
        boton(barra, "Cuidar a otra persona", self.pantalla_bienvenida, "secundario").pack(side="right", padx=4)
        rol = nombre_rol(self.memoria.rol_en(self.paciente) or "")
        etiqueta(barra, f"{self.perfil.get('nombre', '')} ({rol})", 10, False, "white").pack(side="right", padx=12)
        if MODO_DEMO:
            tk.Label(self.contenido, text="Modo demostración: datos de ejemplo guardados en esta computadora. "
                     "Pon la dirección del servidor en config.json para usarla de verdad.",
                     font=(LETRA, 9), bg="#FFF4C2", fg="#5B4300", pady=4).pack(fill="x")
        if not self.editable:
            tk.Label(self.contenido, text="Tu rol solo permite ver: los cambios los hacen familiares y médicos.",
                     font=(LETRA, 9, "bold"), bg="#E6EEFA", fg=C["primario"], pady=4).pack(fill="x")

        self.zona_alertas = tk.Frame(self.contenido, bg=C["fondo"])
        self.zona_alertas.pack(fill="x", padx=12, pady=(8, 0))
        self.estado = etiqueta(self.contenido, "", 9, color=C["suave"])
        self.estado.pack(side="bottom", anchor="w", padx=14, pady=4)

        self.pestanas = ttk.Notebook(self.contenido)
        self.pestanas.pack(fill="both", expand=True, padx=12, pady=8)
        self.pestanas.add(self.crear_inicio(), text="  Inicio  ")
        self.pestanas.add(self.crear_ubicacion(), text="  Ubicación  ")
        self.pestanas.add(self.crear_agenda(), text="  Agenda  ")
        self.pestanas.add(self.crear_medicinas(), text="  Medicinas  ")
        self.pestanas.add(self.crear_familia(), text="  Familia  ")
        self.pestanas.add(self.crear_equipo(), text="  Equipo y ajustes  ")
        self.pestanas.add(self.crear_bitacora(), text="  Bitácora  ")

        self.vueltas = 0
        self.sin_ubicacion_avisada = None  # momento de la última ubicación por la que ya se avisó
        self.alertas_avisadas: set[str] = set()
        self.ultima_alerta_ts = ahora_ms() - 60_000  # solo se avisan las alertas nuevas
        self.recargar_todo()
        self._ciclo = self.after(SEGUNDOS_ACTUALIZACION * 1000, self.ciclo)

    # ------------------------------------------------------ lectura de datos

    def recargar_todo(self):
        """Lee todos los datos del paciente y redibuja las pestañas."""
        pid = self.paciente["id"]
        m = self.memoria

        def leer():
            return {
                "paciente": m.leer_paciente(pid),
                "alertas": m.alertas(pid, 10),
                "medicamentos": m.medicamentos(pid),
                "tomas": m.tomas_de_hoy(pid),
                "agenda": m.agenda(pid),
                "hechos": m.hechos_de_hoy(pid),
                "familiares": m.familiares(pid),
                "equipo": m.equipo(pid),
                "bitacora": m.bitacora(pid),
                "recorrido": m.recorrido_de_hoy(pid),
            }

        self.tareas.lanzar(leer, self._mostrar_todo, self._fallo_silencioso)

    def ciclo(self):
        """Cada pocos segundos: ubicación, batería y alertas nuevas (lecturas pequeñas)."""
        self._ciclo = self.after(SEGUNDOS_ACTUALIZACION * 1000, self.ciclo)
        if not self.datos.get("paciente"):
            return
        self.vueltas += 1
        if self.vueltas % VUELTAS_PARA_RECARGAR == 0:
            self.recargar_todo()
            return
        pid = self.paciente["id"]
        recorrido = self.datos.get("recorrido") or []
        ultimo_punto = recorrido[-1]["ts"] if recorrido else None
        ultima_alerta = max([a["ts"] for a in self.datos.get("alertas", [])] + [self.ultima_alerta_ts])

        def leer():
            return (
                self.memoria.leer_paciente(pid),
                self.memoria.alertas_nuevas(pid, ultima_alerta),
                self.memoria.recorrido_de_hoy(pid, despues_de=ultimo_punto),
                self.memoria.tomas_de_hoy(pid),
                self.memoria.hechos_de_hoy(pid),
            )

        def listo(resultado):
            paciente, alertas_nuevas, puntos_nuevos, tomas, hechos = resultado
            self.datos["paciente"] = paciente or self.datos["paciente"]
            if alertas_nuevas:
                self.datos["alertas"] = sorted(alertas_nuevas + self.datos["alertas"], key=lambda a: -a["ts"])[:10]
            self.datos["recorrido"] = recorrido + puntos_nuevos
            # Lo que marque el paciente (pastillas y actividades) se ve en pocos segundos.
            self.datos["tomas"], self.datos["hechos"] = tomas, hechos
            self.mostrar_inicio()
            self.mostrar_mapa()
            self.mostrar_medicinas()
            self.mostrar_agenda()
            self.mostrar_alertas()

        self.tareas.lanzar(leer, listo, self._fallo_silencioso)

    def _fallo_silencioso(self, error):
        # En el ciclo automático no se abre una ventana por cada falla de internet.
        if self.estado.winfo_exists():
            self.estado.config(text=f"⚠ {error}", fg=C["peligro"])

    def _mostrar_todo(self, datos):
        self.datos = datos
        if datos["paciente"]:
            self.paciente = datos["paciente"]
        self.mostrar_alertas()
        self.mostrar_inicio()
        self.mostrar_mapa()
        self.mostrar_zona()
        self.mostrar_agenda()
        self.mostrar_medicinas()
        self.mostrar_familia()
        self.mostrar_equipo()
        self.mostrar_bitacora()

    def guardar(self, accion, mensaje="Guardado ✔", despues=None):
        """Ejecuta un cambio, avisa abajo y vuelve a leer todo."""
        if not self.editable:
            messagebox.showinfo("Solo lectura", "Tu rol no permite hacer cambios.")
            return

        def listo(resultado):
            self.estado.config(text=f"{mensaje}  ({hora_de()})", fg=C["exito"])
            if despues:
                despues(resultado)
            self.recargar_todo()

        self.tareas.lanzar(accion, listo)

    # ---------------------------------------------------------------- alertas

    def mostrar_alertas(self):
        """Franjas arriba: alertas sin atender (emergencia, zona segura, batería) y celular sin señal."""
        for hijo in self.zona_alertas.winfo_children():
            hijo.destroy()
        nombre = self.paciente["nombre"]
        for alerta in self.datos.get("alertas", []):
            if alerta.get("atendida"):
                continue
            franja = tk.Frame(self.zona_alertas, bg=C["peligro_suave"], padx=12, pady=8,
                              highlightthickness=2, highlightbackground=C["peligro"])
            franja.pack(fill="x", pady=3)
            etiqueta(franja, f"{texto_alerta(alerta, nombre)} · {hace_cuanto(alerta['ts'])}", 13, True, C["peligro"]).pack(side="left")
            boton(franja, "Ya está atendida", lambda a=alerta: self.guardar(
                lambda: self.memoria.marcar_alerta_atendida(self.paciente["id"], a["id"], self.perfil.get("nombre", "")),
                "Alerta marcada como atendida"), "secundario").pack(side="right", padx=4)
            if self.paciente.get("telefono"):
                boton(franja, "Llamar", lambda: llamar(self.paciente["telefono"]), "exito").pack(side="right", padx=4)
            boton(franja, "Ver en el mapa", lambda a=alerta: self.ir_al_mapa(a.get("ubicacion")), "peligro").pack(side="right", padx=4)
            if alerta["id"] not in self.alertas_avisadas and alerta["ts"] >= self.ultima_alerta_ts:
                self.alertas_avisadas.add(alerta["id"])
                self.aviso_emergencia(texto_alerta(alerta, nombre), DETALLE_ALERTA.get(alerta.get("tipo"), ""),
                                      alerta.get("ubicacion"))

        # Si el celular no ha mandado su ubicación en un buen rato, puede estar apagado o sin señal.
        p = self.datos.get("paciente") or self.paciente
        minutos = avisos.minutos_sin_ubicacion(p)
        if minutos is not None:
            texto = f"⚠  No hay ubicación de {nombre} desde {hace_cuanto(p['ubicacion']['ts'])}"
            franja = tk.Frame(self.zona_alertas, bg="#FFF3E6", padx=12, pady=8, highlightthickness=2,
                              highlightbackground=C["aviso"])
            franja.pack(fill="x", pady=3)
            etiqueta(franja, f"{texto}: su celular puede estar apagado, sin batería o sin señal.", 12, True,
                     C["aviso"]).pack(side="left")
            if self.paciente.get("telefono"):
                boton(franja, "Llamar", lambda: llamar(self.paciente["telefono"]), "exito").pack(side="right", padx=4)
            if self.sin_ubicacion_avisada != p["ubicacion"]["ts"]:
                self.sin_ubicacion_avisada = p["ubicacion"]["ts"]
                self.aviso_emergencia(texto, "Su celular puede estar apagado, sin batería o sin señal. "
                                             "Esta es su última ubicación conocida.", p["ubicacion"], C["aviso"])

    def aviso_emergencia(self, titulo: str, detalle: str, ubicacion: dict | None, color: str | None = None):
        """Ventana de color encima de todo, con sonido y voz."""
        color = color or C["peligro"]
        ventana = tk.Toplevel(self, bg=color, padx=30, pady=24)
        ventana.title("Aviso de Memoria")
        ventana.attributes("-topmost", True)
        for _ in range(3):
            self.bell()
        self.voz.decir(f"Atención. {titulo.split(' ', 1)[-1]}.")
        tk.Label(ventana, text=titulo, font=(LETRA, 22, "bold"), fg="white", bg=color).pack()
        tk.Label(ventana, text=detalle, font=(LETRA, 13), fg="white", bg=color, wraplength=520).pack(pady=8)
        botones = tk.Frame(ventana, bg=color)
        botones.pack()
        boton(botones, "Ver en el mapa", lambda: (self.ir_al_mapa(ubicacion), ventana.destroy()), "secundario").pack(side="left", padx=4)
        if self.paciente.get("telefono"):
            boton(botones, f"Llamar a {self.paciente['nombre']}", lambda: llamar(self.paciente["telefono"]), "exito").pack(side="left", padx=4)
        boton(botones, "Cerrar", ventana.destroy, "secundario").pack(side="left", padx=4)

    # ----------------------------------------------------------------- inicio

    def crear_inicio(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"], padx=8, pady=8)
        pagina.columnconfigure((0, 1), weight=1, uniform="col")
        pagina.rowconfigure(1, weight=1)

        estado = tarjeta(pagina)
        estado.grid(row=0, column=0, columnspan=2, sticky="we", pady=(0, 8))
        self.inicio_foto = tk.Label(estado, bg=C["tarjeta"])
        self.inicio_foto.pack(side="left", padx=(0, 14))
        textos = tk.Frame(estado, bg=C["tarjeta"])
        textos.pack(side="left", fill="x", expand=True)
        self.inicio_nombre = etiqueta(textos, "", 18, True)
        self.inicio_ubicacion = etiqueta(textos, "", 11, color=C["suave"])
        self.inicio_bateria = etiqueta(textos, "", 11, True)
        self.inicio_vinculo = etiqueta(textos, "", 10, color=C["suave"])
        for widget in (self.inicio_nombre, self.inicio_ubicacion, self.inicio_bateria, self.inicio_vinculo):
            widget.pack(anchor="w")
        acciones = tk.Frame(estado, bg=C["tarjeta"])
        acciones.pack(side="right")
        boton(acciones, "Llamar", lambda: self.paciente.get("telefono") and llamar(self.paciente["telefono"]), "exito").pack(fill="x", pady=2)
        boton(acciones, "Cómo llegar", self.como_llegar, "secundario").pack(fill="x", pady=2)

        medicinas = tarjeta(pagina, "Medicinas de hoy")
        medicinas.grid(row=1, column=0, sticky="nsew", padx=(0, 4))
        self.inicio_dosis = tabla(medicinas, [("hora", "Hora", 150), ("medicina", "Medicina", 140), ("estado", "Estado", 140)])
        self.inicio_dosis.marco.pack(fill="both", expand=True)

        sigue = tarjeta(pagina, "Agenda de hoy")
        sigue.grid(row=1, column=1, sticky="nsew", padx=(4, 0))
        self.inicio_agenda = tabla(sigue, [("hora", "Hora", 130), ("actividad", "Actividad", 190), ("estado", "Estado", 110)])
        self.inicio_agenda.marco.pack(fill="both", expand=True)
        return pagina

    def mostrar_inicio(self):
        p = self.datos.get("paciente") or self.paciente
        foto = imagen_redonda(p.get("foto"), p["nombre"], 72)
        self.imagenes["inicio"] = foto
        self.inicio_foto.config(image=foto)
        self.inicio_nombre.config(text=p["nombre"])
        ubicacion = p.get("ubicacion")
        if ubicacion:
            vieja = ahora_ms() - ubicacion["ts"] > 30 * 60_000
            aviso = "  ⚠ puede que su celular esté apagado o sin internet" if vieja else ""
            self.inicio_ubicacion.config(text=f"Última ubicación {hace_cuanto(ubicacion['ts'])}{aviso}",
                                         fg=C["aviso"] if vieja else C["suave"])
        else:
            self.inicio_ubicacion.config(text="Sin ubicación todavía", fg=C["suave"])
        bateria = p.get("bateria")
        if bateria is not None:
            self.inicio_bateria.config(text=f"Batería {round(bateria * 100)}%",
                                       fg=C["peligro"] if bateria < 0.2 else C["exito"])
        self.inicio_vinculo.config(
            text="Celular vinculado ✔" if p.get("dispositivoUid") else "Su celular no está vinculado (pestaña Equipo y ajustes)")
        dosis = dosis_del_dia(self.datos.get("medicamentos", []), self.datos.get("tomas", []))
        llenar(self.inicio_dosis, [
            (f"{d['medicamento']['id']}-{d['hora']}",
             (hora_amigable(d["hora"]), d["medicamento"]["nombre"], TEXTO_ESTADO_DOSIS[d["estado"]]))
            for d in dosis
        ])
        actividades = actividades_del_dia(self.datos.get("agenda", []), self.datos.get("hechos", []))
        llenar(self.inicio_agenda, [
            (a["evento"]["id"], (hora_amigable(a["evento"]["hora"]), a["evento"]["titulo"], TEXTO_ESTADO_ACTIVIDAD[a["estado"]]))
            for a in actividades
        ])

    def como_llegar(self):
        ubicacion = (self.datos.get("paciente") or {}).get("ubicacion")
        if ubicacion:
            abrir_url(url_como_llegar(ubicacion["lat"], ubicacion["lng"]))
        else:
            messagebox.showinfo("Sin ubicación", "Todavía no hay ubicación del paciente.")

    # -------------------------------------------------------------- ubicación

    def crear_ubicacion(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"])
        lateral = tarjeta(pagina, "Ubicación")
        lateral.pack(side="right", fill="y", padx=(8, 0))
        self.mapa_info = etiqueta(lateral, "Sin ubicación todavía.", 11, wraplength=220)
        self.mapa_info.pack(anchor="w", pady=(0, 10))
        boton(lateral, "Centrar en la persona", lambda: self.ir_al_mapa(None)).pack(fill="x", pady=3)
        boton(lateral, "Cómo llegar (Google Maps)", self.como_llegar, "secundario").pack(fill="x", pady=3)
        boton(lateral, "Abrir en Google Maps", lambda: self._abrir_en_maps(), "secundario").pack(fill="x", pady=3)
        etiqueta(lateral, "La línea azul es el recorrido de hoy; el círculo verde, su zona segura.", 9,
                 color=C["suave"], wraplength=220).pack(anchor="w", pady=(6, 0))

        # Zona segura: si sale de ella, su celular manda una alerta con su ubicación.
        etiqueta(lateral, "ZONA SEGURA", 9, True, C["suave"]).pack(anchor="w", pady=(14, 2))
        fila = tk.Frame(lateral, bg=C["tarjeta"])
        fila.pack(fill="x")
        etiqueta(fila, "Radio (metros)", 10).pack(side="left")
        self.zona_radio = tk.StringVar(value=str(RADIO_ZONA_PREDETERMINADO))
        tk.Entry(fila, textvariable=self.zona_radio, width=7, font=(LETRA, 10), relief="solid", bd=1).pack(side="right")
        self.zona_activa = tk.BooleanVar(value=True)
        tk.Checkbutton(lateral, text="Avisarme si sale de la zona", variable=self.zona_activa, bg=C["tarjeta"],
                       font=(LETRA, 10)).pack(anchor="w")
        boton(lateral, "Marcar su casa en el mapa", self.marcar_casa_en_mapa, "secundario").pack(fill="x", pady=2)
        boton(lateral, "Su casa es donde está ahora", self.casa_en_ubicacion_actual, "secundario").pack(fill="x", pady=2)
        boton(lateral, "Guardar zona segura", self.guardar_zona).pack(fill="x", pady=2)
        self.zona_info = etiqueta(lateral, "", 9, color=C["suave"], wraplength=220)
        self.zona_info.pack(anchor="w")

        # Domicilio: lo ve en «¿Dónde estoy?» de su app.
        etiqueta(lateral, "DOMICILIO", 9, True, C["suave"]).pack(anchor="w", pady=(12, 2))
        self.casa = {"foto": None, "direccion": tk.StringVar()}
        tk.Entry(lateral, textvariable=self.casa["direccion"], font=(LETRA, 10), relief="solid", bd=1).pack(fill="x")
        fotos = tk.Frame(lateral, bg=C["tarjeta"])
        fotos.pack(fill="x", pady=4)
        self.casa_foto_vista = tk.Label(fotos, bg=C["tarjeta"])
        self.casa_foto_vista.pack(side="left")
        opciones = tk.Frame(fotos, bg=C["tarjeta"])
        opciones.pack(side="left", padx=6)
        boton(opciones, "Foto de la casa…", lambda: self._elegir_foto(self.casa, self.casa_foto_vista, 64), "secundario").pack(fill="x")
        boton(opciones, "Quitar", lambda: self._quitar_foto(self.casa, self.casa_foto_vista, 64), "secundario").pack(fill="x", pady=2)
        boton(lateral, "Guardar domicilio", self.guardar_domicilio).pack(fill="x", pady=2)

        self.mapa = tkintermapview.TkinterMapView(pagina, corner_radius=0, user_agent="MemoriaCuidador/1.0")
        self.mapa.pack(side="left", fill="both", expand=True)
        self.mapa.add_left_click_map_command(self._clic_en_mapa)
        self.marcador = None
        self.camino = None
        self.zona_dibujo = None
        self.zona_centro: tuple[float, float] | None = None
        self.esperando_clic = False
        self.zona_editando = False
        return pagina

    def mostrar_zona(self):
        """Llena el formulario de zona segura y domicilio con lo guardado (si no lo estás editando)."""
        p = self.datos.get("paciente") or self.paciente
        if not self.zona_editando:
            zona = p.get("zonaSegura")
            self.zona_centro = (zona["lat"], zona["lng"]) if zona else None
            self.zona_radio.set(str(zona["radio"]) if zona else str(RADIO_ZONA_PREDETERMINADO))
            self.zona_activa.set(zona.get("activa", True) if zona else True)
            self.zona_info.config(
                text=f"Guardada: {zona['radio']} metros alrededor de su casa." if zona
                else "Todavía no hay zona segura: marca su casa en el mapa.", fg=C["suave"])
            domicilio = p.get("domicilio") or {}
            self.casa["direccion"].set(domicilio.get("direccion", ""))
            self.casa["foto"] = domicilio.get("foto")
            self._mostrar_foto(self.casa, self.casa_foto_vista, "Casa", 64)
        self.dibujar_zona()

    def dibujar_zona(self):
        if self.zona_dibujo:
            self.zona_dibujo.delete()
            self.zona_dibujo = None
        try:
            radio = int(self.zona_radio.get())
        except ValueError:
            radio = 0
        if self.zona_centro and radio > 0:
            self.zona_dibujo = self.mapa.set_polygon(puntos_de_circulo(*self.zona_centro, radio), outline_color=C["exito"],
                                                     fill_color=None, border_width=3)

    def marcar_casa_en_mapa(self):
        self.esperando_clic = True
        self.zona_info.config(text="Haz clic en el mapa donde está su casa.", fg=C["primario"])

    def _clic_en_mapa(self, coordenadas: tuple[float, float]):
        if self.esperando_clic:
            self.esperando_clic = False
            self.zona_editando = True
            self.zona_centro = coordenadas
            self.zona_info.config(text="Listo. Revisa el círculo y toca «Guardar zona segura».", fg=C["suave"])
            self.dibujar_zona()

    def casa_en_ubicacion_actual(self):
        ubicacion = (self.datos.get("paciente") or {}).get("ubicacion")
        if not ubicacion:
            return messagebox.showinfo("Sin ubicación", "Todavía no hay una ubicación de su celular.")
        self.zona_editando = True
        self.zona_centro = (ubicacion["lat"], ubicacion["lng"])
        self.zona_info.config(text="Listo. Revisa el círculo y toca «Guardar zona segura».", fg=C["suave"])
        self.dibujar_zona()

    def guardar_zona(self):
        try:
            radio = int(self.zona_radio.get())
        except ValueError:
            return messagebox.showwarning("Radio no válido", "Escribe el radio en metros, por ejemplo 300.")
        if not self.zona_centro:
            return messagebox.showinfo("Falta la casa", "Primero marca su casa en el mapa.")
        lat, lng = self.zona_centro
        activa = self.zona_activa.get()  # se lee aquí: los datos de la ventana no se tocan desde otro hilo

        def listo(_):
            self.zona_editando = False

        self.guardar(lambda: self.memoria.guardar_zona_segura(self.paciente["id"], lat, lng, radio, activa),
                     "Zona segura guardada ✔", listo)

    def guardar_domicilio(self):
        direccion, foto = self.casa["direccion"].get(), self.casa["foto"]
        self.guardar(lambda: self.memoria.guardar_domicilio(self.paciente["id"], direccion, foto), "Domicilio guardado ✔")

    def mostrar_mapa(self):
        p = self.datos.get("paciente") or {}
        ubicacion = p.get("ubicacion")
        if not ubicacion:
            return
        lat, lng = ubicacion["lat"], ubicacion["lng"]
        precision = f" (±{round(ubicacion['precision'])} m)" if ubicacion.get("precision") else ""
        self.mapa_info.config(text=f"{p['nombre']} estaba aquí {hace_cuanto(ubicacion['ts'])}, "
                                   f"a las {hora_amigable(hora_de(desde_ms(ubicacion['ts'])))}{precision}.")
        if self.marcador:
            self.marcador.set_position(lat, lng)
        else:
            self.marcador = self.mapa.set_marker(lat, lng, text=p["nombre"])
            self.mapa.set_position(lat, lng)
            self.mapa.set_zoom(16)
        puntos = [(punto["lat"], punto["lng"]) for punto in self.datos.get("recorrido", [])]
        if len(puntos) >= 2:
            if self.camino:
                self.camino.set_position_list(puntos)
            else:
                self.camino = self.mapa.set_path(puntos, color=C["primario"], width=4)

    def ir_al_mapa(self, ubicacion: dict | None):
        ubicacion = ubicacion or (self.datos.get("paciente") or {}).get("ubicacion")
        self.pestanas.select(1)
        if ubicacion:
            self.mapa.set_position(ubicacion["lat"], ubicacion["lng"])
            self.mapa.set_zoom(17)

    def _abrir_en_maps(self):
        ubicacion = (self.datos.get("paciente") or {}).get("ubicacion")
        if ubicacion:
            abrir_url(url_ver_en_mapa(ubicacion["lat"], ubicacion["lng"]))

    # ----------------------------------------------------------------- agenda

    def crear_agenda(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"], padx=8, pady=8)
        izquierda = tk.Frame(pagina, bg=C["fondo"])
        izquierda.pack(side="left", fill="both", expand=True, padx=(0, 8))

        # Hoy: lo que ya se hizo. El paciente marca desde su app; aquí se puede marcar y desmarcar.
        hoy = tarjeta(izquierda, "Hoy")
        hoy.pack(fill="both", expand=True, pady=(0, 8))
        self.agenda_hoy = tabla(hoy, [("hora", "Hora", 140), ("actividad", "Actividad", 210), ("estado", "Estado", 220)], 6)
        self.agenda_hoy.marco.pack(fill="both", expand=True)
        acciones = tk.Frame(hoy, bg=C["tarjeta"])
        acciones.pack(fill="x", pady=(6, 0))
        boton(acciones, "Marcar como hecha", self.marcar_actividad, "exito").pack(side="left")
        boton(acciones, "Desmarcar", self.desmarcar_actividad, "secundario").pack(side="left", padx=6)

        lista = tarjeta(izquierda, "Actividades")
        lista.pack(fill="both", expand=True)
        self.agenda_tabla = tabla(lista, [("cuando", "Cuándo", 150), ("hora", "Hora", 150), ("actividad", "Actividad", 260)], 10)
        self.agenda_tabla.marco.pack(fill="both", expand=True)
        etiqueta(lista, "Lo que agregues aparece en «Mi día» del paciente y le avisa a la hora indicada.", 9,
                 color=C["suave"]).pack(anchor="w", pady=(6, 0))

        formulario = tarjeta(pagina, "Actividad")
        formulario.pack(side="right", fill="y")
        campos = tk.Frame(formulario, bg=C["tarjeta"])
        campos.pack(fill="x")
        self.ev = {
            "titulo": campo(campos, 0, "¿Qué es?", 28),
            "hora": campo(campos, 2, "Hora (HH:MM)", 28),
            "fecha": campo(campos, 4, "Fecha (AAAA-MM-DD)", 28),
            "notas": campo(campos, 5, "Notas", 28),
            "icono": tk.StringVar(value="Actividad"),
            "repetir": tk.StringVar(value="diario"),
            "id": None,
        }
        etiqueta(campos, "Tipo", 10, True).grid(row=1, column=0, sticky="w")
        ttk.Combobox(campos, values=[n for _, n in ICONOS_EVENTO.values()], textvariable=self.ev["icono"],
                     state="readonly", width=26).grid(row=1, column=1, sticky="we", pady=4)
        repetir = tk.Frame(campos, bg=C["tarjeta"])
        repetir.grid(row=3, column=1, sticky="w")
        etiqueta(campos, "¿Cuándo?", 10, True).grid(row=3, column=0, sticky="w")
        for valor, texto in (("diario", "Todos los días"), ("unaVez", "Un día")):
            tk.Radiobutton(repetir, text=texto, value=valor, variable=self.ev["repetir"], bg=C["tarjeta"],
                           font=(LETRA, 10)).pack(side="left")
        atajos = tk.Frame(campos, bg=C["tarjeta"])
        atajos.grid(row=6, column=1, sticky="w")
        boton(atajos, "Hoy", lambda: self.ev["fecha"].set(dia_iso()), "secundario").pack(side="left", padx=(0, 4))
        boton(atajos, "Mañana", lambda: self.ev["fecha"].set(dia_siguiente()), "secundario").pack(side="left")
        botones = tk.Frame(formulario, bg=C["tarjeta"])
        botones.pack(fill="x", pady=(12, 0))
        boton(botones, "Guardar", self.guardar_evento).pack(side="left")
        boton(botones, "Nuevo", self.limpiar_evento, "secundario").pack(side="left", padx=6)
        boton(botones, "Borrar", self.borrar_evento, "peligro").pack(side="right")
        self.agenda_tabla.bind("<<TreeviewSelect>>", self.elegir_evento)
        return pagina

    def mostrar_agenda(self):
        hoy = dia_iso()
        eventos = self.datos.get("agenda", [])
        diarios = sorted((e for e in eventos if e.get("repetir") == "diario"), key=lambda e: a_minutos(e["hora"]))
        de_un_dia = sorted(
            (e for e in eventos if e.get("repetir") == "unaVez" and (e.get("fecha") or "") >= hoy),
            key=lambda e: (e.get("fecha") or "", a_minutos(e["hora"])),
        )
        filas = [(e["id"], ("Todos los días", hora_amigable(e["hora"]), e["titulo"])) for e in diarios]
        filas += [(e["id"], ("Hoy" if e["fecha"] == hoy else e["fecha"], hora_amigable(e["hora"]), e["titulo"])) for e in de_un_dia]
        llenar(self.agenda_tabla, filas)
        filas_hoy = []
        for a in actividades_del_dia(eventos, self.datos.get("hechos", [])):
            estado = TEXTO_ESTADO_ACTIVIDAD[a["estado"]]
            if a["hecho"]:
                estado += f" a las {hora_amigable(hora_de(desde_ms(a['hecho']['hechoEn'])))} ({self._quien(a['hecho'].get('marcadoPor'))})"
            filas_hoy.append((a["evento"]["id"], (hora_amigable(a["evento"]["hora"]), a["evento"]["titulo"], estado)))
        llenar(self.agenda_hoy, filas_hoy)

    def _quien(self, marcado_por: str | None) -> str:
        """Quién marcó algo: «María» si fue desde su app, o el nombre del cuidador."""
        return self.paciente["nombre"] if marcado_por in (None, "paciente") else marcado_por

    def marcar_actividad(self):
        seleccion = self.agenda_hoy.selection()
        if not seleccion:
            return messagebox.showinfo("Elige una actividad", "Selecciona en la tabla «Hoy» la actividad que ya se hizo.")
        evento_id = seleccion[0]
        # Cualquiera del equipo puede marcar (también los vecinos que la acompañan).
        self.tareas.lanzar(
            lambda: self.memoria.marcar_hecho(self.paciente["id"], evento_id, self.perfil.get("nombre", "Cuidador")),
            lambda _: self.recargar_todo(),
        )

    def desmarcar_actividad(self):
        seleccion = self.agenda_hoy.selection()
        if not seleccion:
            return messagebox.showinfo("Elige una actividad", "Selecciona en la tabla «Hoy» la actividad que quieres desmarcar.")
        evento_id = seleccion[0]
        self.guardar(lambda: self.memoria.desmarcar_hecho(self.paciente["id"], evento_id), "Actividad desmarcada")

    def elegir_evento(self, _evento=None):
        seleccion = self.agenda_tabla.selection()
        evento = next((e for e in self.datos.get("agenda", []) if seleccion and e["id"] == seleccion[0]), None)
        if not evento:
            return
        self.ev["id"] = evento["id"]
        self.ev["titulo"].set(evento["titulo"])
        self.ev["hora"].set(evento["hora"])
        self.ev["fecha"].set(evento.get("fecha") or "")
        self.ev["notas"].set(evento.get("notas", ""))
        self.ev["icono"].set(ICONOS_EVENTO.get(evento.get("icono"), ("", "Otro"))[1])
        self.ev["repetir"].set(evento.get("repetir", "diario"))

    def limpiar_evento(self):
        self.ev["id"] = None
        for clave in ("titulo", "hora", "fecha", "notas"):
            self.ev[clave].set("")
        self.ev["repetir"].set("diario")
        self.agenda_tabla.selection_remove(self.agenda_tabla.selection())

    def guardar_evento(self):
        hora = normalizar_hora(self.ev["hora"].get())
        repetir = self.ev["repetir"].get()
        fecha = self.ev["fecha"].get().strip()
        if not self.ev["titulo"].get().strip():
            return messagebox.showwarning("Falta información", "Escribe qué actividad es.")
        if not hora:
            return messagebox.showwarning("Hora no válida", "Escribe la hora como 08:00 o 17:30.")
        if repetir == "unaVez" and not FECHA_VALIDA.match(fecha):
            return messagebox.showwarning("Fecha no válida", "Escribe la fecha como AAAA-MM-DD o usa Hoy / Mañana.")
        datos = {
            "titulo": self.ev["titulo"].get().strip(),
            "hora": hora,
            "repetir": repetir,
            "fecha": fecha if repetir == "unaVez" else None,
            "icono": CLAVE_DE_ICONO.get(self.ev["icono"].get(), "otro"),
            "notas": self.ev["notas"].get().strip(),
        }
        evento_id = self.ev["id"]
        self.guardar(lambda: self.memoria.guardar_evento(self.paciente["id"], datos, evento_id), "Actividad guardada ✔",
                     lambda _: self.limpiar_evento())

    def borrar_evento(self):
        if self.ev["id"] and messagebox.askyesno("Borrar", f"¿Borrar «{self.ev['titulo'].get()}» de la agenda?"):
            evento_id = self.ev["id"]
            self.guardar(lambda: self.memoria.borrar(self.paciente["id"], "agenda", evento_id), "Actividad borrada",
                         lambda _: self.limpiar_evento())

    # -------------------------------------------------------------- medicinas

    def crear_medicinas(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"], padx=8, pady=8)
        izquierda = tk.Frame(pagina, bg=C["fondo"])
        izquierda.pack(side="left", fill="both", expand=True, padx=(0, 8))
        hoy = tarjeta(izquierda, "Hoy")
        hoy.pack(fill="both", expand=True, pady=(0, 8))
        self.med_hoy = tabla(hoy, [("hora", "Hora", 160), ("medicina", "Medicina", 160), ("estado", "Estado", 160)], 6)
        self.med_hoy.marco.pack(fill="both", expand=True)
        acciones = tk.Frame(hoy, bg=C["tarjeta"])
        acciones.pack(fill="x", pady=(6, 0))
        boton(acciones, "Marcar como tomada", self.marcar_tomada, "exito").pack(side="left")
        boton(acciones, "Desmarcar", self.desmarcar_tomada, "secundario").pack(side="left", padx=6)
        etiqueta(hoy, "Márcala si se la diste en persona; desmárcala si se marcó por error. Sin confirmar en 30 minutos "
                      "aparece como «No confirmada».", 9, color=C["suave"], wraplength=520).pack(anchor="w")
        lista = tarjeta(izquierda, "Medicamentos")
        lista.pack(fill="both", expand=True)
        self.med_tabla = tabla(lista, [("nombre", "Nombre", 150), ("dosis", "Dosis", 160), ("horarios", "Horarios", 220)], 7)
        self.med_tabla.marco.pack(fill="both", expand=True)

        formulario = tarjeta(pagina, "Medicamento")
        formulario.pack(side="right", fill="y")
        self.med_foto_vista = tk.Label(formulario, bg=C["tarjeta"])
        self.med_foto_vista.pack()
        fotos = tk.Frame(formulario, bg=C["tarjeta"])
        fotos.pack(pady=4)
        boton(fotos, "Foto de la pastilla…", lambda: self._elegir_foto(self.med, self.med_foto_vista), "secundario").pack(side="left")
        boton(fotos, "Quitar", lambda: self._quitar_foto(self.med, self.med_foto_vista), "secundario").pack(side="left", padx=4)
        campos = tk.Frame(formulario, bg=C["tarjeta"])
        campos.pack(fill="x")
        self.med = {
            "nombre": campo(campos, 0, "Nombre", 28),
            "dosis": campo(campos, 1, "Dosis", 28),
            "horarios": campo(campos, 2, "Horarios", 28),
            "indicaciones": campo(campos, 3, "Indicaciones", 28),
            "activo": tk.BooleanVar(value=True),
            "foto": None,
            "id": None,
        }
        etiqueta(campos, "Separa los horarios con comas: 08:00, 20:00", 9, color=C["suave"]).grid(row=4, column=1, sticky="w")
        tk.Checkbutton(campos, text="Recordatorios activos", variable=self.med["activo"], bg=C["tarjeta"],
                       font=(LETRA, 10)).grid(row=5, column=1, sticky="w", pady=4)
        botones = tk.Frame(formulario, bg=C["tarjeta"])
        botones.pack(fill="x", pady=(12, 0))
        boton(botones, "Guardar", self.guardar_medicamento).pack(side="left")
        boton(botones, "Nuevo", self.limpiar_medicamento, "secundario").pack(side="left", padx=6)
        boton(botones, "Borrar", self.borrar_medicamento, "peligro").pack(side="right")
        self.med_tabla.bind("<<TreeviewSelect>>", self.elegir_medicamento)
        self._mostrar_foto(self.med, self.med_foto_vista)
        return pagina

    def mostrar_medicinas(self):
        dosis = dosis_del_dia(self.datos.get("medicamentos", []), self.datos.get("tomas", []))
        self._dosis = {f"{d['medicamento']['id']}|{d['hora']}": d for d in dosis}
        filas = []
        for clave, d in self._dosis.items():
            estado = TEXTO_ESTADO_DOSIS[d["estado"]]
            if d["toma"]:
                estado += f" a las {hora_amigable(hora_de(desde_ms(d['toma']['tomadaEn'])))} ({self._quien(d['toma'].get('marcadaPor'))})"
            filas.append((clave, (hora_amigable(d["hora"]), d["medicamento"]["nombre"], estado)))
        llenar(self.med_hoy, filas)
        llenar(self.med_tabla, [
            (m["id"], (m["nombre"] + ("" if m.get("activo", True) else " (pausado)"), m.get("dosis", ""),
                       ", ".join(hora_amigable(h) for h in m.get("horarios", []))))
            for m in self.datos.get("medicamentos", [])
        ])

    def marcar_tomada(self):
        seleccion = self.med_hoy.selection()
        if not seleccion:
            return messagebox.showinfo("Elige una dosis", "Selecciona en la tabla «Hoy» la dosis que se tomó.")
        d = self._dosis[seleccion[0]]
        self.tareas.lanzar(
            lambda: self.memoria.registrar_toma(self.paciente["id"], d["medicamento"]["id"], d["hora"],
                                                self.perfil.get("nombre", "Cuidador")),
            lambda _: self.recargar_todo(),
        )

    def desmarcar_tomada(self):
        seleccion = self.med_hoy.selection()
        if not seleccion:
            return messagebox.showinfo("Elige una dosis", "Selecciona en la tabla «Hoy» la dosis que quieres desmarcar.")
        d = self._dosis[seleccion[0]]
        if not d["toma"]:
            return messagebox.showinfo("Sin marcar", "Esa dosis no está marcada como tomada.")
        if messagebox.askyesno("Desmarcar", f"¿Desmarcar {d['medicamento']['nombre']} de las {hora_amigable(d['hora'])}? "
                                            "Volverá a aparecer como pendiente y a recordarse."):
            self.guardar(lambda: self.memoria.desmarcar_toma(self.paciente["id"], d["medicamento"]["id"], d["hora"]),
                         "Dosis desmarcada")

    def elegir_medicamento(self, _evento=None):
        seleccion = self.med_tabla.selection()
        med = next((m for m in self.datos.get("medicamentos", []) if seleccion and m["id"] == seleccion[0]), None)
        if not med:
            return
        self.med.update(id=med["id"], foto=med.get("foto"))
        self.med["nombre"].set(med["nombre"])
        self.med["dosis"].set(med.get("dosis", ""))
        self.med["horarios"].set(", ".join(med.get("horarios", [])))
        self.med["indicaciones"].set(med.get("indicaciones", ""))
        self.med["activo"].set(med.get("activo", True))
        self._mostrar_foto(self.med, self.med_foto_vista)

    def limpiar_medicamento(self):
        self.med.update(id=None, foto=None)
        for clave in ("nombre", "dosis", "horarios", "indicaciones"):
            self.med[clave].set("")
        self.med["activo"].set(True)
        self._mostrar_foto(self.med, self.med_foto_vista)
        self.med_tabla.selection_remove(self.med_tabla.selection())

    def guardar_medicamento(self):
        horarios = [normalizar_hora(h) for h in self.med["horarios"].get().split(",") if h.strip()]
        if not self.med["nombre"].get().strip() or not horarios:
            return messagebox.showwarning("Falta información", "Escribe el nombre y al menos un horario.")
        if None in horarios:
            return messagebox.showwarning("Horario no válido", "Escribe los horarios como 08:00, 20:00.")
        datos = {
            "nombre": self.med["nombre"].get().strip(),
            "dosis": self.med["dosis"].get().strip(),
            "horarios": sorted(set(horarios), key=a_minutos),
            "indicaciones": self.med["indicaciones"].get().strip(),
            "activo": self.med["activo"].get(),
            "foto": self.med["foto"],
        }
        med_id = self.med["id"]
        self.guardar(lambda: self.memoria.guardar_medicamento(self.paciente["id"], datos, med_id),
                     "Medicamento guardado ✔", lambda _: self.limpiar_medicamento())

    def borrar_medicamento(self):
        if self.med["id"] and messagebox.askyesno("Borrar", f"¿Borrar {self.med['nombre'].get()}? Se quitan sus recordatorios."):
            med_id = self.med["id"]
            self.guardar(lambda: self.memoria.borrar(self.paciente["id"], "medicamentos", med_id), "Medicamento borrado",
                         lambda _: self.limpiar_medicamento())

    # ---------------------------------------------------------------- familia

    def crear_familia(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"], padx=8, pady=8)
        lista = tarjeta(pagina, "Familia y personas cercanas")
        lista.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.fam_tabla = tabla(lista, [("nombre", "Nombre", 160), ("parentesco", "Parentesco", 140), ("edad", "Edad", 60)], 16)
        self.fam_tabla.marco.pack(fill="both", expand=True)
        etiqueta(lista, "Cada persona tiene un QR para imprimir y pegar junto a su foto: al escanearlo, "
                        "la app del paciente muestra quién es y lo dice en voz alta.", 9, color=C["suave"],
                 wraplength=420).pack(anchor="w", pady=(6, 0))

        formulario = tarjeta(pagina, "Familiar")
        formulario.pack(side="right", fill="y")
        arriba = tk.Frame(formulario, bg=C["tarjeta"])
        arriba.pack(fill="x")
        izquierda = tk.Frame(arriba, bg=C["tarjeta"])
        izquierda.pack(side="left")
        self.fam_foto_vista = tk.Label(izquierda, bg=C["tarjeta"])
        self.fam_foto_vista.pack()
        boton(izquierda, "Elegir foto…", lambda: self._elegir_foto(self.fam, self.fam_foto_vista), "secundario").pack(fill="x", pady=2)
        boton(izquierda, "Quitar foto", lambda: self._quitar_foto(self.fam, self.fam_foto_vista), "secundario").pack(fill="x")
        derecha = tk.Frame(arriba, bg=C["tarjeta"])
        derecha.pack(side="left", padx=(14, 0))
        self.fam_qr = tk.Canvas(derecha, width=170, height=170, bg="white", highlightthickness=0)
        self.fam_qr.pack()
        boton(derecha, "Guardar tarjeta para imprimir…", self.guardar_tarjeta_qr, "secundario").pack(fill="x", pady=4)

        campos = tk.Frame(formulario, bg=C["tarjeta"])
        campos.pack(fill="x", pady=(10, 0))
        self.fam = {
            "nombre": campo(campos, 0, "Nombre", 30),
            "parentesco": tk.StringVar(),
            "edad": campo(campos, 2, "Edad", 30),
            "telefono": campo(campos, 3, "Teléfono", 30),
            "foto": None,
            "id": None,
        }
        etiqueta(campos, "¿Qué es del paciente?", 10, True).grid(row=1, column=0, sticky="w", padx=(0, 10))
        ttk.Combobox(campos, values=PARENTESCOS, textvariable=self.fam["parentesco"], width=28).grid(row=1, column=1, sticky="we", pady=4)
        etiqueta(campos, "Datos que le ayuden a recordar", 10, True).grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 2))
        self.fam_notas = tk.Text(campos, width=40, height=4, font=(LETRA, 10), relief="solid", bd=1, wrap="word")
        self.fam_notas.grid(row=5, column=0, columnspan=2, sticky="we")
        etiqueta(campos, "Todo esto se le lee en voz alta al abrir su ficha.", 9, color=C["suave"]).grid(row=6, column=0, columnspan=2, sticky="w")
        botones = tk.Frame(formulario, bg=C["tarjeta"])
        botones.pack(fill="x", pady=(12, 0))
        boton(botones, "Guardar", self.guardar_familiar).pack(side="left")
        boton(botones, "Nuevo", self.limpiar_familiar, "secundario").pack(side="left", padx=6)
        boton(botones, "Borrar", self.borrar_familiar, "peligro").pack(side="right")
        self.fam_tabla.bind("<<TreeviewSelect>>", self.elegir_familiar)
        self._mostrar_foto(self.fam, self.fam_foto_vista)
        return pagina

    def mostrar_familia(self):
        llenar(self.fam_tabla, [
            (f["id"], (f["nombre"], f.get("parentesco", ""), f.get("edad") or ""))
            for f in self.datos.get("familiares", [])
        ])

    def elegir_familiar(self, _evento=None):
        seleccion = self.fam_tabla.selection()
        familiar = next((f for f in self.datos.get("familiares", []) if seleccion and f["id"] == seleccion[0]), None)
        if not familiar:
            return
        self.fam.update(id=familiar["id"], foto=familiar.get("foto"))
        self.fam["nombre"].set(familiar["nombre"])
        self.fam["parentesco"].set(familiar.get("parentesco", ""))
        self.fam["edad"].set(str(familiar.get("edad") or ""))
        self.fam["telefono"].set(familiar.get("telefono", ""))
        self.fam_notas.delete("1.0", "end")
        self.fam_notas.insert("1.0", familiar.get("notas", ""))
        self._mostrar_foto(self.fam, self.fam_foto_vista)
        dibujar_qr(self.fam_qr, qr_de_familiar(familiar["id"]), 170)

    def limpiar_familiar(self):
        self.fam.update(id=None, foto=None)
        for clave in ("nombre", "parentesco", "edad", "telefono"):
            self.fam[clave].set("")
        self.fam_notas.delete("1.0", "end")
        self.fam_qr.delete("all")
        self._mostrar_foto(self.fam, self.fam_foto_vista)
        self.fam_tabla.selection_remove(self.fam_tabla.selection())

    def guardar_familiar(self):
        if not self.fam["nombre"].get().strip():
            return messagebox.showwarning("Falta información", "Escribe el nombre.")
        edad = self.fam["edad"].get().strip()
        datos = {
            "nombre": self.fam["nombre"].get().strip(),
            "parentesco": self.fam["parentesco"].get().strip(),
            "edad": int(edad) if edad.isdigit() else None,
            "telefono": self.fam["telefono"].get().strip(),
            "notas": self.fam_notas.get("1.0", "end").strip(),
            "foto": self.fam["foto"],
        }
        familiar_id = self.fam["id"]

        def despues(nuevo_id):
            # Al guardar se muestra su QR, listo para imprimir.
            self.fam["id"] = nuevo_id
            dibujar_qr(self.fam_qr, qr_de_familiar(nuevo_id), 170)

        self.guardar(lambda: self.memoria.guardar_familiar(self.paciente["id"], datos, familiar_id), "Familiar guardado ✔", despues)

    def borrar_familiar(self):
        if self.fam["id"] and messagebox.askyesno("Borrar", f"¿Borrar a {self.fam['nombre'].get()}? Su QR dejará de funcionar."):
            familiar_id = self.fam["id"]
            self.guardar(lambda: self.memoria.borrar(self.paciente["id"], "familiares", familiar_id), "Familiar borrado",
                         lambda _: self.limpiar_familiar())

    def guardar_tarjeta_qr(self):
        if not self.fam["id"]:
            return messagebox.showinfo("Primero guarda", "Guarda o elige un familiar para generar su QR.")
        familiar = {"id": self.fam["id"], "nombre": self.fam["nombre"].get(),
                    "parentesco": self.fam["parentesco"].get(), "foto": self.fam["foto"]}
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Guardar tarjeta con QR", defaultextension=".png",
            initialfile=f"QR {familiar['nombre']}.png", filetypes=[("Imagen PNG", "*.png")],
        )
        if ruta:
            tarjeta_qr_para_imprimir(familiar).save(ruta)
            if messagebox.askyesno("Tarjeta guardada", "¿Abrirla para imprimirla?"):
                os.startfile(ruta)

    # ------------------------------------------------------ equipo y ajustes

    def crear_equipo(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"], padx=8, pady=8)
        pagina.columnconfigure((0, 1), weight=1, uniform="col")
        pagina.rowconfigure(1, weight=1)

        datos = tarjeta(pagina, "Datos del paciente")
        datos.grid(row=0, column=0, sticky="nsew", padx=(0, 4), pady=(0, 8))
        arriba = tk.Frame(datos, bg=C["tarjeta"])
        arriba.pack(fill="x")
        self.pac_foto_vista = tk.Label(arriba, bg=C["tarjeta"])
        self.pac_foto_vista.pack(side="left")
        fotos = tk.Frame(arriba, bg=C["tarjeta"])
        fotos.pack(side="left", padx=10)
        self.pac = {"foto": None}
        boton(fotos, "Elegir foto…", lambda: self._elegir_foto(self.pac, self.pac_foto_vista), "secundario").pack(fill="x", pady=2)
        boton(fotos, "Quitar", lambda: self._quitar_foto(self.pac, self.pac_foto_vista), "secundario").pack(fill="x")
        campos = tk.Frame(datos, bg=C["tarjeta"])
        campos.pack(fill="x", pady=(8, 0))
        self.pac.update(
            nombre=campo(campos, 0, "Nombre", 26),
            telefono=campo(campos, 1, "Su teléfono", 26),
            contacto_nombre=campo(campos, 2, "Contacto principal", 26),
            contacto_telefono=campo(campos, 3, "Teléfono del contacto", 26),
            emergencia=campo(campos, 4, "Número de emergencias", 26),
        )
        etiqueta(datos, "El contacto principal recibe la llamada del botón «Necesito ayuda».", 9, color=C["suave"]).pack(anchor="w")
        acciones_datos = tk.Frame(datos, bg=C["tarjeta"])
        acciones_datos.pack(fill="x", pady=(6, 0))
        boton(acciones_datos, "Tarjeta de identificación…", self.guardar_tarjeta_identificacion, "secundario").pack(side="left")
        boton(acciones_datos, "Guardar datos", self.guardar_paciente).pack(side="right")

        celular = tarjeta(pagina, "Celular del paciente")
        celular.grid(row=0, column=1, sticky="nsew", padx=(4, 0), pady=(0, 8))
        self.cel_estado = etiqueta(celular, "", 11, True)
        self.cel_estado.pack(anchor="w")
        etiqueta(celular, "1. Instala Memoria en el celular o la PC del paciente.\n"
                          "2. Ábrela y escribe (o escanea) este código.\n"
                          "3. Acepta el permiso de ubicación.", 10, color=C["suave"]).pack(anchor="w", pady=6)
        fila = tk.Frame(celular, bg=C["tarjeta"])
        fila.pack(fill="x")
        self.cel_qr = tk.Canvas(fila, width=150, height=150, bg="white", highlightthickness=0)
        self.cel_qr.pack(side="left")
        self.cel_codigo = etiqueta(fila, "", 26, True)
        self.cel_codigo.pack(side="left", padx=16)
        acciones = tk.Frame(celular, bg=C["tarjeta"])
        acciones.pack(fill="x", pady=(8, 0))
        boton(acciones, "Generar código", self.codigo_celular).pack(side="left")
        boton(acciones, "Desvincular celular", self.desvincular_celular, "peligro").pack(side="right")

        equipo = tarjeta(pagina, "Equipo de cuidado")
        equipo.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.equipo_tabla = tabla(equipo, [("nombre", "Nombre", 220), ("rol", "Rol", 140), ("telefono", "Teléfono", 160)], 5)
        self.equipo_tabla.marco.pack(fill="both", expand=True)
        invitar = tk.Frame(equipo, bg=C["tarjeta"])
        invitar.pack(fill="x", pady=(8, 0))
        boton(invitar, "Llamar al seleccionado", self.llamar_miembro, "exito").pack(side="left")
        etiqueta(invitar, "   Invitar como:", 10, True).pack(side="left")
        self.rol_invitacion = tk.StringVar(value=ROLES[0][1])
        ttk.Combobox(invitar, values=[nombre for _, nombre, _ in ROLES], textvariable=self.rol_invitacion,
                     state="readonly", width=16).pack(side="left", padx=4)
        boton(invitar, "Crear código de invitación", self.codigo_invitacion, "secundario").pack(side="left", padx=4)
        self.invitacion = etiqueta(invitar, "", 12, True, C["primario"])
        self.invitacion.pack(side="left", padx=10)
        salir = tk.Frame(equipo, bg=C["tarjeta"])
        salir.pack(fill="x", pady=(8, 0))
        boton(salir, "Quitar del equipo al seleccionado", self.quitar_miembro, "peligro").pack(side="left")
        boton(salir, "Dejar de cuidar a esta persona", self.dejar_de_cuidar, "secundario").pack(side="left", padx=6)
        boton(salir, "Aviso de privacidad", lambda: mostrar_aviso_privacidad(self), "secundario").pack(side="right")
        return pagina

    def mostrar_equipo(self):
        p = self.datos.get("paciente") or self.paciente
        self.pac["foto"] = p.get("foto")
        self._mostrar_foto(self.pac, self.pac_foto_vista, nombre=p["nombre"])
        contacto = p.get("contactoPrincipal") or {}
        self.pac["nombre"].set(p["nombre"])
        self.pac["telefono"].set(p.get("telefono", ""))
        self.pac["contacto_nombre"].set(contacto.get("nombre", ""))
        self.pac["contacto_telefono"].set(contacto.get("telefono", ""))
        self.pac["emergencia"].set(p.get("numeroEmergencia") or NUMERO_EMERGENCIA)
        self.cel_estado.config(
            text="✔ Celular vinculado" if p.get("dispositivoUid") else "Sin vincular",
            fg=C["exito"] if p.get("dispositivoUid") else C["aviso"],
        )
        llenar(self.equipo_tabla, [
            (m["id"], (m["nombre"] + (" (tú)" if m["id"] == self.memoria.uid else ""), nombre_rol(m.get("rol", "")), m.get("telefono", "")))
            for m in self.datos.get("equipo", [])
        ])

    def guardar_paciente(self):
        if not self.pac["nombre"].get().strip():
            return messagebox.showwarning("Falta información", "Escribe el nombre.")
        contacto = (self.pac["contacto_nombre"].get().strip(), self.pac["contacto_telefono"].get().strip())
        cambios = {
            "nombre": self.pac["nombre"].get().strip(),
            "telefono": self.pac["telefono"].get().strip(),
            "foto": self.pac["foto"],
            "contactoPrincipal": {"nombre": contacto[0], "telefono": contacto[1]} if all(contacto) else None,
            "numeroEmergencia": self.pac["emergencia"].get().strip() or NUMERO_EMERGENCIA,
        }
        self.guardar(lambda: self.memoria.actualizar_paciente(self.paciente["id"], cambios), "Datos del paciente guardados ✔")

    def codigo_celular(self):
        def listo(codigo):
            self.cel_codigo.config(text=codigo)
            dibujar_qr(self.cel_qr, qr_de_vinculo(codigo), 150)

        self.guardar(lambda: self.memoria.crear_codigo(self.paciente["id"], self.paciente["nombre"], "dispositivo"),
                     "Código creado: vence en 24 horas", listo)

    def desvincular_celular(self):
        if messagebox.askyesno("Desvincular", "Su celular dejará de estar conectado: ya no verás su ubicación ni "
                                              "recibirás sus alertas. Para conectarlo otra vez, genera un código nuevo. ¿Continuar?"):
            self.guardar(lambda: self.memoria.desvincular_celular(self.paciente["id"]), "Celular desvinculado")

    def quitar_miembro(self):
        seleccion = self.equipo_tabla.selection()
        miembro = next((m for m in self.datos.get("equipo", []) if seleccion and m["id"] == seleccion[0]), None)
        if not miembro:
            return messagebox.showinfo("Elige a alguien", "Selecciona en la tabla a la persona que quieres quitar del equipo.")
        if miembro["id"] == self.memoria.uid:
            return self.dejar_de_cuidar()
        nombre = self.paciente["nombre"]
        if messagebox.askyesno("Quitar del equipo", f"{miembro['nombre']} dejará de ver a {nombre} y de recibir sus "
                                                    "alertas. Puede volver si alguien le manda otro código. ¿Continuar?"):
            self.tareas.lanzar(
                lambda: self.memoria.quitar_del_equipo(self.paciente["id"], miembro["id"]),
                lambda _: (self.estado.config(text=f"{miembro['nombre']} ya no está en el equipo", fg=C["exito"]),
                           self.recargar_todo()),
            )

    def dejar_de_cuidar(self):
        nombre = self.paciente["nombre"]
        if messagebox.askyesno("Dejar de cuidar", f"Ya no verás a {nombre} ni recibirás sus alertas. El resto del "
                                                  "equipo la sigue cuidando, y puedes volver con un código de invitación. "
                                                  "¿Continuar?"):
            self.tareas.lanzar(lambda: self.memoria.dejar_de_cuidar(self.paciente["id"]), lambda _: self.arrancar())

    def guardar_tarjeta_identificacion(self):
        paciente = self.datos.get("paciente") or self.paciente
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Guardar tarjeta de identificación", defaultextension=".png",
            initialfile=f"Tarjeta de {paciente['nombre']}.png", filetypes=[("Imagen PNG", "*.png")],
        )
        if ruta:
            tarjeta_identificacion_para_imprimir(paciente).save(ruta)
            if messagebox.askyesno("Tarjeta guardada", "Imprímela, recórtala y ponla en su cartera o en una pulsera. "
                                                       "¿Abrirla ahora?"):
                os.startfile(ruta)

    def codigo_invitacion(self):
        rol = next(valor for valor, nombre, _ in ROLES if nombre == self.rol_invitacion.get())

        def listo(codigo):
            self.invitacion.config(text=f"Código: {codigo}")
            self.clipboard_clear()
            self.clipboard_append(
                f"Te invito a cuidar a {self.paciente['nombre']} con Memoria Cuidador. "
                f"Crea tu cuenta y usa el código {codigo} (vence en 24 horas)."
            )
            self.estado.config(text="Invitación copiada: pégala en WhatsApp o en un correo.", fg=C["exito"])

        self.guardar(lambda: self.memoria.crear_codigo(self.paciente["id"], self.paciente["nombre"], "cuidador", rol),
                     "Código de invitación creado", listo)

    def llamar_miembro(self):
        seleccion = self.equipo_tabla.selection()
        miembro = next((m for m in self.datos.get("equipo", []) if seleccion and m["id"] == seleccion[0]), None)
        if miembro and miembro.get("telefono"):
            llamar(miembro["telefono"])

    # --------------------------------------------------------------- bitácora

    def crear_bitacora(self) -> tk.Frame:
        pagina = tk.Frame(self.pestanas, bg=C["fondo"], padx=8, pady=8)
        nueva = tarjeta(pagina, "Nueva nota")
        nueva.pack(fill="x", pady=(0, 8))
        self.nota_texto = tk.Text(nueva, height=3, font=(LETRA, 11), relief="solid", bd=1, wrap="word")
        self.nota_texto.pack(fill="x")
        etiqueta(nueva, "Por ejemplo: «Hoy estuvo desorientada en la tarde, preguntó por su mamá». Útil para el médico.",
                 9, color=C["suave"]).pack(anchor="w")
        acciones = tk.Frame(nueva, bg=C["tarjeta"])
        acciones.pack(fill="x", pady=(6, 0))
        boton(acciones, "Reporte semanal para el médico (PDF)…", self.guardar_reporte, "secundario").pack(side="left")
        boton(acciones, "Guardar nota", self.guardar_nota).pack(side="right")
        lista = tarjeta(pagina, "Notas del equipo")
        lista.pack(fill="both", expand=True)
        self.notas = tk.Text(lista, font=(LETRA, 11), relief="flat", wrap="word", bg=C["tarjeta"], state="disabled")
        self.notas.tag_configure("autor", font=(LETRA, 10, "bold"), foreground=C["suave"])
        self.notas.pack(fill="both", expand=True)
        return pagina

    def mostrar_bitacora(self):
        self.notas.config(state="normal")
        self.notas.delete("1.0", "end")
        for nota in self.datos.get("bitacora", []):
            cuando = desde_ms(nota["ts"])
            self.notas.insert("end", f"{nota['autor']} · {fecha_larga(cuando)}, {hora_amigable(hora_de(cuando))}\n", "autor")
            self.notas.insert("end", f"{nota['texto']}\n\n")
        if not self.datos.get("bitacora"):
            self.notas.insert("end", "Sin notas todavía.")
        self.notas.config(state="disabled")

    def guardar_reporte(self):
        """PDF con las pastillas, actividades, alertas y notas de los últimos 7 días."""
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Guardar reporte semanal", defaultextension=".pdf",
            initialfile=f"Reporte de {self.paciente['nombre']} {dia_iso()}.pdf", filetypes=[("PDF", "*.pdf")],
        )
        if not ruta:
            return
        self.estado.config(text="Preparando el reporte…", fg=C["suave"])

        def listo(_):
            self.estado.config(text="Reporte guardado ✔", fg=C["exito"])
            if messagebox.askyesno("Reporte listo", "¿Abrirlo ahora?"):
                os.startfile(ruta)

        self.tareas.lanzar(lambda: reporte_pdf(self.memoria.semana(self.paciente["id"]), ruta), listo)

    def guardar_nota(self):
        texto = self.nota_texto.get("1.0", "end").strip()
        if not texto:
            return
        # Cualquiera del equipo puede escribir notas, también los vecinos.
        self.tareas.lanzar(
            lambda: self.memoria.agregar_nota(self.paciente["id"], texto, self.perfil.get("nombre", "Cuidador")),
            lambda _: (self.nota_texto.delete("1.0", "end"), self.recargar_todo()),
        )

    # ----------------------------------------------------------------- fotos

    def _mostrar_foto(self, formulario: dict, vista: tk.Label, nombre: str | None = None, lado: int = 110):
        nombre = nombre or (formulario["nombre"].get() if "nombre" in formulario and formulario["nombre"].get() else "?")
        imagen = imagen_redonda(formulario.get("foto"), nombre, lado, cuadrada=True)
        self.imagenes[str(vista)] = imagen
        vista.config(image=imagen)

    def _elegir_foto(self, formulario: dict, vista: tk.Label, lado: int = 110):
        try:
            foto = elegir_foto(self)
        except Exception as error:
            return mostrar_error(error)
        if foto:
            formulario["foto"] = foto
            self._mostrar_foto(formulario, vista, lado=lado)

    def _quitar_foto(self, formulario: dict, vista: tk.Label, lado: int = 110):
        formulario["foto"] = None
        self._mostrar_foto(formulario, vista, lado=lado)


def main():
    AppCuidador().mainloop()


if __name__ == "__main__":
    main()
