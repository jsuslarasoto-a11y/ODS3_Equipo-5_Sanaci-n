"""Genera la bitácora del proyecto Memoria en PDF.

Desde la carpeta memoria-python:
    .venv\\Scripts\\python.exe docs\\generar_bitacora.py

Usa las fuentes, estilos y piezas de generar_pdf.py. El PDF queda junto a las dos carpetas
del proyecto: Desktop\\Claude Lycks\\Bitacora-proyecto-Memoria.pdf
Para agregar avances, escribe un nuevo día en contenido() y vuelve a correr el script.
"""

from datetime import datetime

import pypdfium2
from reportlab.graphics.shapes import Circle, Drawing, Line
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer

import generar_pdf as g  # está en esta misma carpeta

SALIDA = g.RAIZ.parent / "Bitacora-proyecto-Memoria.pdf"
AZUL_EXPO, MORADO_PYTHON = "#1F5FBF", "#6A3FA0"


def dia(d: int) -> str:
    """'Martes 3 de noviembre': el día de la semana lo calcula el propio programa."""
    return g.fechas.fecha_larga(datetime(2026, 11, d))


def titulo(texto: str) -> list:
    """Título de sección, con su marcador en el panel lateral del PDF."""
    return [g._con_marca(Paragraph(g.md(texto), g.E["h2"]), 0, texto)]


def puntos(lista: list[str]) -> list:
    """Viñetas sin el espacio final, para poder poner sub-viñetas justo debajo."""
    return g.vinetas(lista)[:-1]


def sub(lista: list[str]) -> list:
    """Viñetas de segundo nivel."""
    estilo = ParagraphStyle("sub", parent=g.E["vineta"], leftIndent=32, bulletIndent=20, spaceAfter=2)
    return [Paragraph(g.md(t), estilo, bulletText="–") for t in lista] + [Spacer(1, 3)]


def linea_de_tiempo() -> Drawing:
    momentos = [(3, "Expo y Firebase"), (4, "Contraseña y APK"), (5, "Arreglo de la APK"), (6, "Guía y .zip"),
                (9, "Todo en Python"), (10, "PDF del código"), (11, "Bitácora"), (12, "Servidor y mejoras")]
    d = Drawing(g.ANCHO, 64)
    x0, x1, y = 30, g.ANCHO - 30, 34
    d.add(Line(x0, y, x1, y, strokeColor=g.LINEA, strokeWidth=2.5))
    paso = (x1 - x0) / (len(momentos) - 1)
    for i, (numero, texto) in enumerate(momentos):
        x = x0 + i * paso
        color = colors.HexColor(AZUL_EXPO if numero <= 6 else MORADO_PYTHON)
        d.add(Circle(x, y, 6.5, fillColor=color, strokeColor=colors.white, strokeWidth=1.5))
        g.rotulo(d, x, y + 14, f"{numero} nov", 8.6, "#1B2733", fuente="Texto-Negrita")
        g.rotulo(d, x, y - 21, texto, 7.2)
    return d


def cifras() -> list:
    archivos = g.archivos_del_proyecto()
    lineas = sum(g.numero_de_lineas(a) for a in archivos if a.endswith(".py"))
    apks = [g.RAIZ / "apk" / f"memoria-{app}.apk" for app in ("paciente", "cuidador")]
    tamanos = " y ".join(f"{a.stem.split('-')[1]} {a.stat().st_size / 1e6:.0f} MB" for a in apks if a.exists())
    paginas = len(pypdfium2.PdfDocument(str(g.SALIDA))) if g.SALIDA.exists() else "?"
    return g.tabla(["", "Versión Expo (memoria-app)", "Versión Python (memoria-python)"], [
        ["Lenguaje", "TypeScript (React Native)", "Python 3.12"],
        ["Base de datos", "Firebase (servicio de Google)", "Servidor propio en Python: Flask + SQLite"],
        ["Código", "78 archivos, 6,045 líneas", f"{len(archivos)} archivos ({lineas:,} líneas de Python)"],
        ["Pantallas", "Expo Go o app compilada", "tkinter en la computadora, Flet en el celular"],
        ["APK", "Paciente, compilada en la nube de Expo", f"Paciente y cuidador ({tamanos}), por recompilar"],
        ["Documentación", "`GUIA-DEL-CODIGO.md`, `CODIGO-COMPLETO.md` y el .zip",
         f"README, guía y PDF explicativo de {paginas} páginas"],
    ], [80, 190, 210])


def contenido() -> list:
    H: list = [Spacer(1, 128)]
    H += g.p(
        "Registro del trabajo que hice en el proyecto **Memoria**: dos apps para personas con Alzheimer que "
        "se usarán en México. **Memoria** es para el paciente y **Memoria Cuidador**, para familiares, médicos "
        "y vecinos. Primero desarrollé una versión con Expo, después rehice el programa completo en Python y al "
        "final le hice su propia base de datos, también en Python.",
    )
    H += g.figura(linea_de_tiempo(), "Azul: versión con Expo (TypeScript). Morado: versión en Python.")
    H += cifras()

    H += titulo(f"{dia(3)}: primera versión con Expo")
    H += puntos([
        "Planeé las dos apps y elegí **Expo (React Native)**, porque con un solo código funciona en Android y "
        "en iPhone. Las puse en su propia carpeta, `memoria-app`.",
        "Programé las dos apps, primero con datos de ejemplo:",
    ])
    H += sub([
        "**Paciente:** fecha y hora con voz, Mi familia, Mis pastillas, Mi día, botón para llamar y botón de "
        "emergencia.",
        "**Cuidador:** mapa, emergencias, agenda, medicinas, familia con QR y equipo de cuidado.",
    ])
    H += puntos([
        "Las corrí con `npm.cmd run paciente` y `npm.cmd run cuidador`, porque PowerShell bloquea el comando "
        "`npm` en mi computadora.",
        "Problemas que resolví:",
    ])
    H += sub([
        "**El cuidador no arrancaba:** la terminal estaba abierta en otra carpeta.",
        "**El cuidador se caía al abrir en el celular:** a Expo Go le faltaba una pieza que usan las "
        "notificaciones. La cargué de forma protegida para que la app ya no se cayera.",
        "**El celular no se conectaba en el Wi-Fi \"Tec\":** esa red no deja que los aparatos se comuniquen "
        "entre sí. Lo resolví con el **modo túnel** de Expo.",
    ])
    H += g.vinetas([
        "Configuré **Firebase**: creé el proyecto `memoria-app-51937`, activé las cuentas con correo y las "
        "anónimas, publiqué las reglas de seguridad y conecté las apps con sus claves. Con eso dejaron el modo "
        "de demostración y empezaron a guardar datos reales.",
        "Corregí que las dos apps compartían la misma sesión en Expo Go.",
    ])

    H += titulo(f"{dia(4)}: contraseña y versiones para celular")
    H += g.vinetas([
        "Al probar la app me di cuenta de que, si olvidaba la contraseña, no había forma de recuperarla. Agregué "
        "**¿Olvidaste tu contraseña?** al cuidador: Firebase manda un correo en español para crear una nueva.",
        "Preparé las versiones de **Android e iPhone** para México: 911, voz en español de México y permisos en "
        "español. Para iPhone hace falta la cuenta de Apple Developer (USD 99 al año).",
        "Creé los dos proyectos en mi cuenta de Expo y mandé a compilar en la nube la **APK del paciente**.",
        "Anoté los pasos pendientes para la app del cuidador: descargar el archivo `google-services.json` de "
        "Firebase y subir la llave de Firebase a Expo.",
    ])

    H += titulo(f"{dia(5)}: la APK se cerraba")
    H += g.vinetas([
        "Volví a encender los servidores de prueba.",
        "Al instalar la APK, se cerraba en cuanto la abría. Encontré la causa: le faltaba `expo-font`, que Expo Go "
        "trae incluido pero la app compilada no. Lo instalé, actualicé los paquetes (la revisión de Expo pasó las "
        "20 pruebas) y mandé a compilar una APK nueva.",
    ])

    H += titulo(f"{dia(6)}: documentación del código")
    H += g.vinetas([
        "Terminó de compilarse la nueva APK del paciente.",
        "Escribí la guía `docs/GUIA-DEL-CODIGO.md` para entender la lógica de las dos apps y empaqueté el "
        "proyecto en `memoria-app-codigo.zip`. El .zip no incluye `node_modules` ni el archivo `.env` con las "
        "claves.",
    ])

    H += titulo(f"{dia(9)}: todo el programa en Python")
    H += puntos([
        "Reuní todo el código de Expo en un solo documento (`CODIGO-COMPLETO.md`, 78 archivos y 6,045 líneas) y "
        "actualicé el .zip.",
        "Decidí rehacer **el programa completo en Python**, en una carpeta nueva, `memoria-python`:",
    ])
    H += sub([
        "**Núcleo** (`memoria/`): la clase `Memoria`. Se conecta al mismo Firebase, así que funciona junto con "
        "las apps de Expo. También tiene modo de demostración.",
        "**Computadora (tkinter):** apps del paciente y del cuidador, con mapa y voz.",
        "**Celular (Flet):** app del paciente con GPS y app del cuidador con mapa.",
        "Además: una prueba del núcleo, el README y una guía.",
    ])
    H += puntos([
        "Seguí todas las instrucciones del README para comprobar que funcionara:",
    ])
    H += sub([
        "La instalación, la prueba y las cuatro ventanas funcionaron.",
        "Mandar la app al celular con Flet no funcionó por la red \"Tec\".",
    ])
    H += g.vinetas([
        "Para compilar la APK hacía falta el **Modo de desarrollador** de Windows. Lo activé y compilé las dos "
        "APK: `memoria-paciente.apk` y `memoria-cuidador.apk`, en la carpeta `memoria-python\\apk`.",
    ])

    H += titulo(f"{dia(10)}: el PDF del código")
    H += g.vinetas([
        "Hice `Explicacion-del-codigo-Memoria.pdf`, que explica todo el código de Python con diagramas y trae el "
        "código completo. Lo genera un programa también en Python, `docs/generar_pdf.py`.",
    ])

    H += titulo(f"{dia(11)}: la bitácora")
    H += g.vinetas([
        "Redacté esta bitácora. Se genera con `docs/generar_bitacora.py`.",
    ])

    H += titulo(f"{dia(12)}: base de datos en Python y mejoras")
    H += puntos([
        "Evalué qué tan útil sería la app en la vida real y qué no funcionaría: la ubicación con la app cerrada, "
        "los avisos con la app del cuidador cerrada, la batería del celular, el riesgo de una doble dosis, que "
        "nunca se había probado en celulares reales y el manejo de datos sensibles.",
        "Hice la **base de datos en Python**: un servidor con Flask y SQLite (carpeta `servidor/`) que reemplaza a "
        "Firebase en esta versión:",
    ])
    H += sub([
        "Contraseñas cifradas con PBKDF2 y sesiones con token.",
        "Reglas de seguridad en `reglas.py`: quién puede ver, crear, cambiar o borrar cada dato.",
        "Recuperación de contraseña con un código de 6 números por Gmail.",
    ])
    H += puntos(["Agregué las mejoras:"])
    H += sub([
        "**Marcar y desmarcar** pastillas y actividades (comer, cenar…): el paciente marca; familiares y médicos "
        "también desmarcan.",
        "**Batería:** con 15% y con 5% el celular manda su ubicación y avisa a la familia.",
        "**Equipo:** quitar a alguien, dejar de cuidar a una persona y desvincular su celular, sin quedarse nunca "
        "sin un familiar.",
        "**Zona segura** con aviso al salir, **«¿Dónde estoy?»**, aviso de **celular sin ubicación** y **tarjeta de "
        "identificación** con QR.",
        "El botón de ayuda además **abre la llamada** y permite mandar la ubicación por **WhatsApp**.",
        "**Foto de cada pastilla**, **reporte semanal en PDF** para el médico y **avisos de privacidad** en las dos "
        "apps.",
    ])
    H += g.vinetas([
        "Escribí `pruebas/prueba_servidor.py`, que prueba las reglas con cuentas de prueba, y probé las cuatro apps. "
        "Corregí que en el celular las ventanas de confirmación se quedaban abiertas.",
        "Escribí la guía `docs/PUBLICAR-SERVIDOR.md` y actualicé el PDF del código.",
    ])

    H += titulo("Dónde está todo")
    H += g.tabla(["Qué", "Dónde (en el Escritorio, carpeta Claude Lycks)"], [
        ["Apps de Expo", "`memoria-app` (con su guía y `CODIGO-COMPLETO.md`)"],
        ["Copia del proyecto de Expo", "`memoria-app-codigo.zip`"],
        ["Programa en Python", "`memoria-python`"],
        ["Base de datos en Python", "`memoria-python\\servidor` (guía: `docs\\PUBLICAR-SERVIDOR.md`)"],
        ["APK de Python", "`memoria-python\\apk`"],
        ["PDF explicativo del código", "`memoria-python\\docs\\Explicacion-del-codigo-Memoria.pdf`"],
        ["Esta bitácora", "`Bitacora-proyecto-Memoria.pdf`"],
        ["Firebase", "Proyecto `memoria-app-51937`, en console.firebase.google.com"],
    ], [150, 330])

    H += titulo("Lo que falta")
    H += puntos([
        "**Publicar el servidor** en PythonAnywhere y configurar Gmail para recuperar contraseñas.",
        "**Recompilar las APK** de Python con la dirección del servidor publicado y probarlas en un celular de verdad.",
        "**Escribir el responsable** del aviso de privacidad en `config.json`.",
        "**APK de Expo del cuidador:** necesita el archivo `google-services.json` de Firebase.",
        "**iPhone:** necesita la cuenta de Apple Developer.",
        "**Mejorar la versión en Python:**",
    ])
    H += sub([
        "En el celular, la ubicación solo se manda con la app abierta.",
        "No hay avisos push: el cuidador ve las alertas con su app abierta.",
        "Todavía no escanea QR, y no tiene voz ni reporte en PDF en el celular.",
    ])
    return H


def pie(canv, doc):
    canv.saveState()
    canv.setStrokeColor(g.LINEA)
    canv.setLineWidth(0.6)
    canv.line(54, 40, letter[0] - 54, 40)
    canv.setFont("Texto", 8)
    canv.setFillColor(g.SUAVE)
    canv.drawString(54, 28, "Bitácora del proyecto Memoria")
    canv.drawRightString(letter[0] - 54, 28, f"Página {doc.page}")
    canv.restoreState()


def primera_pagina(canv, doc):
    ancho, alto = letter
    canv.saveState()
    canv.setFillColor(g.AZUL)
    canv.rect(0, alto - 176, ancho, 176, stroke=0, fill=1)
    canv.setFillColor(colors.white)
    canv.setFont("Texto-Negrita", 10.5)
    canv.drawString(54, alto - 62, "PROYECTO MEMORIA")
    canv.setFont("Texto-Negrita", 34)
    canv.drawString(52, alto - 104, "Bitácora de trabajo")
    canv.setFont("Texto", 13)
    canv.drawString(54, alto - 134, f"Del {dia(3).lower()} al {dia(12).lower()} de 2026")
    canv.restoreState()
    pie(canv, doc)


def main():
    g.registrar_fuentes()
    g.preparar_estilos()
    doc = g.Documento(
        str(SALIDA), pagesize=letter, leftMargin=54, rightMargin=54, topMargin=54, bottomMargin=58,
        title="Bitácora del proyecto Memoria", author="Memoria",
        subject="Registro del trabajo en las apps Memoria y Memoria Cuidador",
    )
    doc.build(g.pegar_titulos(contenido()), onFirstPage=primera_pagina, onLaterPages=pie)
    print(f"Listo: {SALIDA}")


if __name__ == "__main__":
    main()
