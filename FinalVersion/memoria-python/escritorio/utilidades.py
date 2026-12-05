"""Piezas que comparten las dos ventanas de escritorio: tareas en segundo plano, voz,
fotos, códigos QR y ventanas de aviso."""

import io
import os
import queue
import threading
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox

from PIL import Image, ImageDraw, ImageFont, ImageTk

from memoria import qr
from memoria.fotos import bytes_de_foto, iniciales, preparar_foto

COLORES_AVATAR = ["#1F5FBF", "#6A3FA0", "#B04F00", "#1E7B34", "#AD1457", "#00796B"]


class Tareas:
    """Hace las peticiones al servidor en otro hilo para que la ventana no se congele.

    tkinter solo permite tocar la ventana desde el hilo principal, así que el resultado
    se deja en una cola y la ventana lo recoge cada 100 ms.
    """

    def __init__(self, ventana: tk.Misc):
        self.ventana = ventana
        self.cola: queue.Queue = queue.Queue()
        self._pendiente = None
        self._revisar()

    def lanzar(self, funcion, al_terminar=None, al_fallar=None):
        def trabajo():
            try:
                resultado = funcion()
            except Exception as error:  # se muestra en la ventana, no en la consola
                self.cola.put((al_fallar or mostrar_error, error))
            else:
                if al_terminar:
                    self.cola.put((al_terminar, resultado))

        threading.Thread(target=trabajo, daemon=True).start()

    def _revisar(self):
        while not self.cola.empty():
            accion, valor = self.cola.get()
            accion(valor)
        self._pendiente = self.ventana.after(100, self._revisar)

    def detener(self):
        """Deja de revisar la cola (al cerrar la ventana)."""
        if self._pendiente:
            self.ventana.after_cancel(self._pendiente)
            self._pendiente = None


class Voz:
    """Lee textos en voz alta con las voces de Windows, en español si hay una instalada."""

    def __init__(self):
        self.cola: queue.Queue = queue.Queue()
        threading.Thread(target=self._hablar, daemon=True).start()

    def decir(self, texto: str):
        # Si ya había textos esperando, se descartan: solo importa el último.
        while not self.cola.empty():
            self.cola.get_nowait()
        self.cola.put(texto)

    def _hablar(self):
        try:
            import pyttsx3

            motor = pyttsx3.init()
            espanol = next(
                (v for v in motor.getProperty("voices") if "spanish" in v.name.lower() or "es-" in v.id.lower()),
                None,
            )
            if espanol:
                motor.setProperty("voice", espanol.id)
            motor.setProperty("rate", 150)
        except Exception as error:
            print("La voz no está disponible:", error)
            return
        while True:
            texto = self.cola.get()
            try:
                motor.say(texto)
                motor.runAndWait()
            except RuntimeError as error:  # si una frase falla, la voz sigue funcionando para las siguientes
                print("No se pudo decir en voz alta:", error)


def mostrar_error(error: Exception):
    messagebox.showerror("Algo salió mal", str(error))


def abrir_url(url: str):
    webbrowser.open(url)


def llamar(telefono: str):
    """En Windows, 'tel:' abre la app que maneje llamadas (por ejemplo Enlace Móvil)."""
    numero = "".join(c for c in telefono if c.isdigit() or c == "+")
    try:
        os.startfile(f"tel:{numero}")
    except OSError:
        messagebox.showinfo("Llamar", f"Marca este número desde tu teléfono:\n\n{telefono}")


def imagen_redonda(foto: str | None, nombre: str, lado: int, cuadrada: bool = False) -> ImageTk.PhotoImage:
    """La foto de la persona o, si no hay, sus iniciales sobre un color fijo según el nombre."""
    datos = bytes_de_foto(foto)
    if datos:
        imagen = Image.open(io.BytesIO(datos)).convert("RGB").resize((lado, lado))
    else:
        color = COLORES_AVATAR[sum(map(ord, nombre or "?")) % len(COLORES_AVATAR)]
        imagen = Image.new("RGB", (lado, lado), color)
        dibujo = ImageDraw.Draw(imagen)
        try:
            letra = ImageFont.truetype("segoeuib.ttf", int(lado * 0.38))
        except OSError:
            letra = ImageFont.load_default()
        dibujo.text((lado / 2, lado / 2), iniciales(nombre or "?"), fill="white", font=letra, anchor="mm")
    mascara = Image.new("L", (lado, lado), 0)
    forma = ImageDraw.Draw(mascara)
    if cuadrada:
        forma.rounded_rectangle((0, 0, lado, lado), radius=int(lado * 0.12), fill=255)
    else:
        forma.ellipse((0, 0, lado, lado), fill=255)
    fondo = Image.new("RGB", (lado, lado), "white")
    fondo.paste(imagen, (0, 0), mascara)
    return ImageTk.PhotoImage(fondo)


def elegir_foto(ventana: tk.Misc) -> str | None:
    """Abre el explorador para elegir una foto y la deja lista para guardar."""
    ruta = filedialog.askopenfilename(
        parent=ventana,
        title="Elige una foto",
        filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.webp *.bmp"), ("Todos los archivos", "*.*")],
    )
    if not ruta:
        return None
    with open(ruta, "rb") as f:
        return preparar_foto(f.read())


def dibujar_qr(lienzo: tk.Canvas, contenido: str, lado: int):
    """Dibuja el QR en un Canvas, un cuadrito por cada módulo negro."""
    lienzo.delete("all")
    matriz = qr.matriz_qr(contenido)
    celda = lado / len(matriz)
    lienzo.create_rectangle(0, 0, lado, lado, fill="white", outline="white")
    for fila, renglon in enumerate(matriz):
        for col, negro in enumerate(renglon):
            if negro:
                x, y = col * celda, fila * celda
                lienzo.create_rectangle(x, y, x + celda, y + celda, fill="black", outline="black")


def tarjeta_qr_para_imprimir(familiar: dict) -> Image.Image:
    """Imagen con la foto, el nombre y el QR del familiar, lista para imprimir y recortar."""
    ancho, alto = 600, 860
    tarjeta = Image.new("RGB", (ancho, alto), "white")
    dibujo = ImageDraw.Draw(tarjeta)
    dibujo.rounded_rectangle((8, 8, ancho - 8, alto - 8), radius=30, outline="#999999", width=4)
    datos = bytes_de_foto(familiar.get("foto"))
    if datos:
        foto = Image.open(io.BytesIO(datos)).convert("RGB").resize((240, 240))
        tarjeta.paste(foto, ((ancho - 240) // 2, 40))
    try:
        grande = ImageFont.truetype("segoeuib.ttf", 48)
        mediana = ImageFont.truetype("segoeui.ttf", 34)
        chica = ImageFont.truetype("segoeui.ttf", 22)
    except OSError:
        grande = mediana = chica = ImageFont.load_default()
    dibujo.text((ancho / 2, 320), familiar["nombre"], fill="black", font=grande, anchor="mm")
    if familiar.get("parentesco"):
        dibujo.text((ancho / 2, 372), familiar["parentesco"], fill="#1F5FBF", font=mediana, anchor="mm")
    imagen_qr = qr.qrcode.make(qr.qr_de_familiar(familiar["id"]), border=2).get_image().resize((380, 380))
    tarjeta.paste(imagen_qr, ((ancho - 380) // 2, 410))
    dibujo.text((ancho / 2, 815), "Escanéame con la app Memoria", fill="#555555", font=chica, anchor="mm")
    return tarjeta


def tarjeta_identificacion_para_imprimir(paciente: dict) -> Image.Image:
    """Tarjeta para la cartera o una pulsera: si la persona se pierde, quien la encuentre escanea el QR
    con cualquier celular (sin la app ni internet) y ve a quién llamar."""
    ancho, alto = 1012, 638  # proporción de una tarjeta de crédito, a buena resolución
    tarjeta = Image.new("RGB", (ancho, alto), "white")
    dibujo = ImageDraw.Draw(tarjeta)
    dibujo.rounded_rectangle((6, 6, ancho - 6, alto - 6), radius=36, outline="#C62828", width=8)
    dibujo.rectangle((6, 6, ancho - 6, 110), fill="#C62828")
    try:
        titulo = ImageFont.truetype("segoeuib.ttf", 46)
        grande = ImageFont.truetype("segoeuib.ttf", 52)
        normal = ImageFont.truetype("segoeui.ttf", 32)
        chica = ImageFont.truetype("segoeui.ttf", 24)
    except OSError:
        titulo = grande = normal = chica = ImageFont.load_default()
    dibujo.text((40, 58), "SI ME ENCUENTRAS, AYÚDAME", fill="white", font=titulo, anchor="lm")
    datos = bytes_de_foto(paciente.get("foto"))
    if datos:
        tarjeta.paste(Image.open(io.BytesIO(datos)).convert("RGB").resize((170, 170)), (40, 140))
    x = 230 if datos else 40
    dibujo.text((x, 170), paciente["nombre"], fill="black", font=grande, anchor="lm")
    dibujo.text((x, 230), "Tengo Alzheimer y a veces me desoriento.", fill="#333333", font=normal, anchor="lm")
    contacto = paciente.get("contactoPrincipal") or {}
    y = 340
    if contacto.get("telefono"):
        dibujo.text((40, y), f"Llama a {contacto['nombre']}:", fill="#333333", font=normal, anchor="lm")
        dibujo.text((40, y + 60), contacto["telefono"], fill="#C62828", font=grande, anchor="lm")
        y += 140
    dibujo.text((40, y), f"Emergencias: {paciente.get('numeroEmergencia') or '911'}", fill="#333333", font=normal, anchor="lm")
    imagen_qr = qr.qrcode.make(qr.texto_identificacion(paciente), border=1).get_image().resize((300, 300))
    tarjeta.paste(imagen_qr, (ancho - 340, alto - 360))
    dibujo.text((ancho - 190, alto - 40), "Escanéame con la cámara", fill="#555555", font=chica, anchor="mm")
    return tarjeta


def mostrar_aviso_privacidad(padre: tk.Misc, al_aceptar=None, al_rechazar=None):
    """Ventana con el aviso de privacidad. Si se pasa `al_aceptar`, tiene los botones Acepto / No acepto."""
    from memoria.privacidad import aviso_completo

    ventana = tk.Toplevel(padre, bg="white", padx=20, pady=16)
    ventana.title("Aviso de privacidad")
    ventana.geometry("640x620")
    ventana.transient(padre)
    texto = tk.Text(ventana, wrap="word", font=("Segoe UI", 11), relief="flat", bg="white", padx=6)
    barra = tk.Scrollbar(ventana, command=texto.yview)
    texto.configure(yscrollcommand=barra.set)
    texto.tag_configure("titulo", font=("Segoe UI", 12, "bold"), foreground="#1F5FBF", spacing1=10, spacing3=4)
    texto.insert("end", "Aviso de privacidad de Memoria\n", "titulo")
    for titulo, parrafo in aviso_completo():
        texto.insert("end", f"{titulo}\n", "titulo")
        texto.insert("end", f"{parrafo}\n")
    texto.config(state="disabled")
    botones = tk.Frame(ventana, bg="white")
    botones.pack(side="bottom", fill="x", pady=(10, 0))
    barra.pack(side="right", fill="y")
    texto.pack(side="left", fill="both", expand=True)

    def responder(accion):
        ventana.destroy()
        if accion:
            accion()

    estilo = {"font": ("Segoe UI", 10, "bold"), "relief": "flat", "padx": 14, "pady": 6, "cursor": "hand2"}
    if al_aceptar:
        tk.Button(botones, text="Acepto", bg="#1F5FBF", fg="white", command=lambda: responder(al_aceptar), **estilo).pack(side="right")
        tk.Button(botones, text="No acepto", bg="#E6EEFA", fg="#1F5FBF", command=lambda: responder(al_rechazar),
                  **estilo).pack(side="right", padx=6)
    else:
        tk.Button(botones, text="Cerrar", bg="#E6EEFA", fg="#1F5FBF", command=ventana.destroy, **estilo).pack(side="right")
    return ventana
