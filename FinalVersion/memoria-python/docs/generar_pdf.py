"""Genera el PDF que explica todo el código de Memoria (versión Python).

Desde la carpeta memoria-python:
    .venv\\Scripts\\python.exe -m pip install reportlab pygments
    .venv\\Scripts\\python.exe docs\\generar_pdf.py

El resultado queda en docs/Explicacion-del-codigo-Memoria.pdf.

- Los capítulos de explicación están escritos aquí abajo, uno por función (`capitulo_1`, …).
- Los fragmentos de código se sacan de los archivos reales en el momento de generar el PDF
  (se buscan por nombre de función con el módulo `ast`), así que sus números de línea
  siempre coinciden con el programa.
- El apéndice con el código completo también se arma leyendo los archivos: si cambias el
  programa y vuelves a correr este script, el apéndice queda al día solo.
"""

import ast
import math
import re
import sys
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from pygments import lex
from pygments.lexers import JsonLexer, PythonLexer, TextLexer, TOMLLexer
from pygments.token import Token
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.flowables import HRFlowable
from reportlab.platypus.tableofcontents import TableOfContents

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

# El propio programa ayuda a escribir su manual: fechas en español, ejemplos y tablas reales.
from memoria import fechas, modelos, qr  # noqa: E402

SALIDA = RAIZ / "docs" / "Explicacion-del-codigo-Memoria.pdf"
CARPETA_FUENTES = Path("C:/Windows/Fonts")

ANCHO = letter[0] - 2 * 54  # ancho útil de la página (márgenes de 54 pt = 0.75 pulgadas)
TAM_CODIGO = 7.4

# Colores (los mismos de las apps).
AZUL = colors.HexColor("#1F5FBF")
TINTA = colors.HexColor("#1B2733")
SUAVE = colors.HexColor("#5B6770")
LINEA = colors.HexColor("#DDE3E8")

# Archivos del apéndice, en orden de lectura. Lo que no esté aquí se agrega al final.
ORDEN_ARCHIVOS = [
    "memoria/__init__.py", "memoria/config.py", "memoria/modelos.py", "memoria/fechas.py",
    "memoria/geo.py", "memoria/avisos.py", "memoria/qr.py", "memoria/fotos.py", "memoria/sesion.py",
    "memoria/privacidad.py", "memoria/errores.py", "memoria/servidor_remoto.py", "memoria/almacen_demo.py",
    "memoria/semilla_demo.py", "memoria/reporte.py", "memoria/api.py",
    "servidor/__init__.py", "servidor/errores.py", "servidor/configuracion.py", "servidor/base_datos.py",
    "servidor/cuentas.py", "servidor/reglas.py", "servidor/datos.py", "servidor/correo.py", "servidor/app.py",
    "servidor/__main__.py", "servidor/wsgi.py", "servidor/config_servidor.ejemplo.json", "servidor/requirements.txt",
    "escritorio/__init__.py", "escritorio/utilidades.py", "escritorio/paciente.py", "escritorio/cuidador.py",
    "movil/comun.py", "movil/paciente/main.py", "movil/paciente/pyproject.toml",
    "movil/cuidador/main.py", "movil/cuidador/pyproject.toml", "movil/construir.py",
    "pruebas/__init__.py", "pruebas/prueba_nucleo.py", "pruebas/prueba_servidor.py",
    "requirements.txt", "config.ejemplo.json",
]
DESCRIPCION_NO_PYTHON = {
    "movil/paciente/pyproject.toml": "Configuración para compilar la app del paciente con flet build: nombre, dependencias y permisos.",
    "movil/cuidador/pyproject.toml": "Configuración para compilar la app del cuidador con flet build.",
    "requirements.txt": "Librerías que hay que instalar en la computadora, con sus versiones exactas.",
    "config.ejemplo.json": "Plantilla de config.json: la dirección del servidor y el responsable del aviso de privacidad.",
    "servidor/config_servidor.ejemplo.json": "Plantilla de config_servidor.json: la base de datos y la cuenta de Gmail.",
    "servidor/requirements.txt": "La librería que hay que instalar en PythonAnywhere: Flask.",
}


# ---------------------------------------------------------------------------
# Archivos del proyecto
# ---------------------------------------------------------------------------

def leer(ruta: str) -> str:
    return (RAIZ / ruta).read_text(encoding="utf-8")


def archivos_del_proyecto() -> list[str]:
    """Los archivos del apéndice: primero los de ORDEN_ARCHIVOS y luego cualquier .py nuevo."""
    excluir = {".venv", "build", "__pycache__", "docs", "apk"}
    encontrados = sorted(
        p.relative_to(RAIZ).as_posix() for p in RAIZ.rglob("*.py")
        if not excluir & set(p.relative_to(RAIZ).parts)
        # construir.py copia memoria/ y comun.py dentro de cada app mientras compila
        and not p.relative_to(RAIZ).as_posix().startswith(("movil/paciente/memoria", "movil/cuidador/memoria"))
        and p.relative_to(RAIZ).as_posix() not in ("movil/paciente/comun.py", "movil/cuidador/comun.py")
    )
    orden = [a for a in ORDEN_ARCHIVOS if (RAIZ / a).exists()]
    return orden + [a for a in encontrados if a not in orden]


def descripcion(ruta: str) -> str:
    if ruta in DESCRIPCION_NO_PYTHON:
        return DESCRIPCION_NO_PYTHON[ruta]
    doc = ast.get_docstring(ast.parse(leer(ruta))) or ""
    return doc.split("\n\n")[0].replace("\n", " ") or "(Archivo vacío: solo marca la carpeta como paquete de Python.)"


def numero_de_lineas(ruta: str) -> int:
    texto = leer(ruta)
    return len(texto.splitlines()) if texto.strip() else 0


# ---------------------------------------------------------------------------
# Fuentes y estilos
# ---------------------------------------------------------------------------

def registrar_fuentes():
    archivos = {
        "Texto": "segoeui.ttf", "Texto-Negrita": "segoeuib.ttf",
        "Texto-Cursiva": "segoeuii.ttf", "Texto-NegritaCursiva": "segoeuiz.ttf",
        "Codigo": "consola.ttf", "Codigo-Negrita": "consolab.ttf",
        "Codigo-Cursiva": "consolai.ttf", "Codigo-NegritaCursiva": "consolaz.ttf",
        # Para los emojis del código (💊, 🚨…): Consolas no los tiene.
        "Simbolos": "seguisym.ttf", "Emoji": "seguiemj.ttf",
    }
    faltan = [a for a in archivos.values() if not (CARPETA_FUENTES / a).exists()]
    if faltan:
        sys.exit("Faltan estas fuentes de Windows: " + ", ".join(faltan))
    for nombre, archivo in archivos.items():
        pdfmetrics.registerFont(TTFont(nombre, str(CARPETA_FUENTES / archivo)))
    for familia in ("Texto", "Codigo"):
        pdfmetrics.registerFontFamily(
            familia, normal=familia, bold=f"{familia}-Negrita",
            italic=f"{familia}-Cursiva", boldItalic=f"{familia}-NegritaCursiva",
        )


E: dict[str, ParagraphStyle] = {}
CMAP: dict[str, dict] = {}
GUTTER = 0.0


def preparar_estilos():
    global GUTTER
    for nombre in ("Codigo", "Simbolos", "Emoji"):
        CMAP[nombre] = pdfmetrics.getFont(nombre).face.charToGlyph
    GUTTER = pdfmetrics.stringWidth("000000", "Codigo", TAM_CODIGO)

    base = ParagraphStyle("p", fontName="Texto", fontSize=10, leading=14.6, textColor=TINTA, spaceAfter=6)
    E["p"] = base
    E["h1"] = ParagraphStyle("h1", parent=base, fontName="Texto-Negrita", fontSize=22, leading=27,
                             textColor=AZUL, spaceAfter=4)
    E["h2"] = ParagraphStyle("h2", parent=base, fontName="Texto-Negrita", fontSize=14, leading=18,
                             spaceBefore=14, spaceAfter=6, keepWithNext=1)
    E["h3"] = ParagraphStyle("h3", parent=base, fontName="Texto-Negrita", fontSize=11, leading=15,
                             textColor=AZUL, spaceBefore=8, spaceAfter=3, keepWithNext=1)
    E["vineta"] = ParagraphStyle("vineta", parent=base, leftIndent=16, bulletIndent=4, spaceAfter=3)
    E["celda"] = ParagraphStyle("celda", parent=base, fontSize=8.7, leading=11.4, spaceAfter=0)
    E["celda_titulo"] = ParagraphStyle("celda_titulo", parent=E["celda"], fontName="Texto-Negrita",
                                       textColor=colors.white)
    E["nota"] = ParagraphStyle("nota", parent=base, fontSize=9.4, leading=13.4, spaceAfter=2)
    E["pie"] = ParagraphStyle("pie", parent=base, fontSize=7.8, leading=10, textColor=SUAVE,
                              spaceAfter=2, keepWithNext=1)
    E["figura"] = ParagraphStyle("figura", parent=base, fontSize=8, leading=10.5, textColor=SUAVE,
                                 alignment=1, spaceBefore=4)
    fondo_codigo = colors.HexColor("#F4F6F9")
    E["codigo"] = ParagraphStyle(
        "codigo", fontName="Codigo", fontSize=TAM_CODIGO, leading=9.3, textColor=TINTA,
        backColor=fondo_codigo, leftIndent=GUTTER, firstLineIndent=-GUTTER, borderPadding=(0, 0, 0, 5),
    )
    E["codigo_relleno"] = ParagraphStyle("codigo_relleno", parent=E["codigo"], fontSize=3, leading=4)
    E["ejemplo"] = ParagraphStyle(
        "ejemplo", fontName="Codigo", fontSize=8, leading=10.4, textColor=TINTA,
        backColor=fondo_codigo, leftIndent=9, borderPadding=(0, 0, 0, 9),
    )
    E["ejemplo_relleno"] = ParagraphStyle("ejemplo_relleno", parent=E["ejemplo"], fontSize=3, leading=4)
    E["toc0"] = ParagraphStyle("toc0", parent=base, fontName="Texto-Negrita", fontSize=10.5, leading=15,
                               spaceBefore=5, spaceAfter=0)
    E["toc1"] = ParagraphStyle("toc1", parent=base, fontSize=9, leading=12.4, leftIndent=16, spaceAfter=0)


def md(texto: str) -> str:
    """Mini formato para escribir los textos: `código`, **negrita** y *cursiva*."""
    partes = escape(texto).split("`")
    for i, parte in enumerate(partes):
        if i % 2:  # lo que estaba entre comillas invertidas es código: se deja tal cual
            partes[i] = f'<font name="Codigo" color="#9C2A00">{parte}</font>'
            continue
        while "**" in parte:
            parte = parte.replace("**", "<b>", 1).replace("**", "</b>", 1)
        partes[i] = re.sub(r"\*([^*]+?)\*", r"<i>\1</i>", parte)
    return "".join(partes)


def pegar_titulos(historia: list) -> list:
    """Une cada título con el bloque que lo sigue (código, nota o figura) para que no quede
    solo al final de una página. reportlab no lo hace por su cuenta con los KeepTogether."""
    resultado: list = []
    for elemento in historia:
        if isinstance(elemento, KeepTogether):
            titulos = []
            while resultado and isinstance(resultado[-1], Paragraph) and resultado[-1].getKeepWithNext():
                titulos.insert(0, resultado.pop())
            if titulos:
                elemento = KeepTogether(titulos + list(elemento._content))
        resultado.append(elemento)
    return resultado


# ---------------------------------------------------------------------------
# Piezas del documento
# ---------------------------------------------------------------------------

_marcas = [0]


def _con_marca(parrafo: Paragraph, nivel: int, texto: str) -> Paragraph:
    """Marca un título para el índice y para los marcadores del PDF."""
    _marcas[0] += 1
    parrafo._marca = (nivel, texto.replace("`", ""), f"marca{_marcas[0]}")
    return parrafo


def h1(texto: str) -> list:
    return [PageBreak(), _con_marca(Paragraph(md(texto), E["h1"]), 0, texto),
            HRFlowable(width="100%", thickness=1.4, color=AZUL, spaceBefore=2, spaceAfter=12)]


def h2(texto: str) -> list:
    return [_con_marca(Paragraph(md(texto), E["h2"]), 1, texto)]


def h3(texto: str) -> list:
    return [Paragraph(md(texto), E["h3"])]


def p(*textos: str) -> list:
    return [Paragraph(md(t), E["p"]) for t in textos]


def vinetas(lista: list[str], numeradas=False) -> list:
    return [
        Paragraph(md(t), E["vineta"], bulletText=f"{i}." if numeradas else "•")
        for i, t in enumerate(lista, 1)
    ] + [Spacer(1, 4)]


def tabla(encabezados: list[str], filas: list, anchos: list[float]) -> list:
    escala = ANCHO / sum(anchos)
    datos = [[Paragraph(md(h), E["celda_titulo"]) for h in encabezados]]
    datos += [[Paragraph(md(str(celda)), E["celda"]) for celda in fila] for fila in filas]
    t = Table(datos, colWidths=[a * escala for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINEA),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return [t, Spacer(1, 10)]


def nota(tipo: str, titulo: str, *textos: str) -> list:
    color, fondo = {
        "idea": ("#1F5FBF", "#EAF1FB"),
        "ojo": ("#B04F00", "#FFF3E6"),
        "practica": ("#1E7B34", "#EAF6EC"),
    }[tipo]
    contenido = [Paragraph(f'<font color="{color}"><b>{md(titulo)}</b></font>', E["nota"])]
    contenido += [Paragraph(md(t), E["nota"]) for t in textos]
    t = Table([[contenido]], colWidths=[ANCHO])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(fondo)),
        ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor(color)),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return [KeepTogether([t]), Spacer(1, 10)]


# ---------------------------------------------------------------------------
# Código con colores
# ---------------------------------------------------------------------------

def color_de(tipo) -> tuple[str, bool, bool]:
    """Color, negrita y cursiva de cada tipo de palabra (parecido a PyCharm o VS Code)."""
    if tipo in Token.Comment:
        return "#8C8C8C", False, True
    if tipo in Token.Literal.String.Doc:
        return "#067D17", False, True
    if tipo in Token.Literal.String.Affix or tipo in Token.Literal.String.Interpol:
        return "#0033B3", False, False
    if tipo in Token.Literal.String:
        return "#067D17", False, False
    if tipo in Token.Literal.Number:
        return "#1750EB", False, False
    if tipo in Token.Keyword or tipo in Token.Operator.Word:
        return "#0033B3", True, False
    if tipo in Token.Name.Builtin.Pseudo:
        return "#94558D", False, False
    if tipo in Token.Name.Builtin:
        return "#000080", False, False
    if tipo in Token.Name.Decorator:
        return "#9E880D", False, False
    if tipo in Token.Name.Function or tipo in Token.Name.Class:
        return "#00627A", True, False
    if tipo in Token.Name.Tag:
        return "#871094", False, False
    return "#1B1F23", False, False


def lexer_para(ruta: str):
    opciones = {"stripnl": False, "ensurenl": True}
    if ruta.endswith(".py"):
        return PythonLexer(**opciones)
    if ruta.endswith(".toml"):
        return TOMLLexer(**opciones)
    if ruta.endswith(".json"):
        return JsonLexer(**opciones)
    return TextLexer(**opciones)


def colorear(lineas: list[str], lexer) -> list[list[tuple[str, str, str]]]:
    """Cada línea como lista de (carácter, fuente, color)."""
    resultado: list[list] = [[]]
    for tipo, valor in lex("\n".join(lineas), lexer):
        color, negrita, cursiva = color_de(tipo)
        sufijo = {(True, True): "-NegritaCursiva", (True, False): "-Negrita",
                  (False, True): "-Cursiva", (False, False): ""}[(negrita, cursiva)]
        for c in valor.replace("\t", "    "):
            if c == "\n":
                resultado.append([])
            elif c != "\ufe0f":  # selector de variante de los emojis: no se dibuja
                resultado[-1].append((c, "Codigo" + sufijo, color))
    if len(resultado) > len(lineas):
        resultado = resultado[:len(lineas)]
    return resultado


def linea_xml(caracteres: list[tuple[str, str, str]]) -> str:
    """Una línea de código como texto con etiquetas <font> para un Paragraph de reportlab."""
    partes: list[str] = []
    grupo: list[str] = []
    clave = None
    primero = next((i for i, (c, _, _) in enumerate(caracteres) if c != " "), len(caracteres))
    for i, (c, fuente, color) in enumerate(caracteres):
        if c == " ":
            siguiente = caracteres[i + 1][0] if i + 1 < len(caracteres) else ""
            # La sangría y los espacios repetidos no se pueden cortar; el último espacio sí,
            # para que las líneas muy largas se partan en un lugar razonable.
            pieza = "&#160;" if i < primero or siguiente == " " else " "
            nueva = clave or (fuente, color)
        else:
            cp = ord(c)
            if cp not in CMAP["Codigo"]:
                fuente = "Simbolos" if cp in CMAP["Simbolos"] else "Emoji" if cp in CMAP["Emoji"] else fuente
                if fuente.startswith("Codigo"):
                    c = "?"
            pieza = escape(c)
            nueva = (fuente, color)
        if nueva != clave:
            if grupo:
                partes.append(f'<font name="{clave[0]}" color="{clave[1]}">{"".join(grupo)}</font>')
            grupo, clave = [], nueva
        grupo.append(pieza)
    if grupo:
        partes.append(f'<font name="{clave[0]}" color="{clave[1]}">{"".join(grupo)}</font>')
    return "".join(partes) or "&#160;"


def bloque_de_codigo(lineas: list[str], primera: int, lexer) -> list:
    """Párrafos de código con número de línea a la izquierda."""
    parrafos = [Paragraph("&#160;", E["codigo_relleno"])]
    for numero, caracteres in enumerate(colorear(lineas, lexer), primera):
        etiqueta = str(numero).rjust(4).replace(" ", "&#160;") + "&#160;&#160;"
        parrafos.append(Paragraph(
            f'<font name="Codigo" color="#A3ACB5">{etiqueta}</font>{linea_xml(caracteres)}', E["codigo"]
        ))
    parrafos.append(Paragraph("&#160;", E["codigo_relleno"]))
    return parrafos


def ejemplo(texto: str, lenguaje: str = "py") -> list:
    """Código de ejemplo escrito para la explicación (sin números de línea)."""
    lineas = texto.strip("\n").split("\n")
    lexer = lexer_para("x." + lenguaje)
    parrafos = [Paragraph("&#160;", E["ejemplo_relleno"])]
    parrafos += [Paragraph(linea_xml(c), E["ejemplo"]) for c in colorear(lineas, lexer)]
    parrafos.append(Paragraph("&#160;", E["ejemplo_relleno"]))
    return [KeepTogether(parrafos), Spacer(1, 10)]


_arboles: dict[str, ast.Module] = {}


def ubicar(ruta: str, nombre: str) -> tuple[int, int]:
    """Primera y última línea de una función o clase. Acepta 'Clase.metodo' o 'main.funcion'."""
    if ruta not in _arboles:
        _arboles[ruta] = ast.parse(leer(ruta))
    nodos, nodo = _arboles[ruta].body, None
    for parte in nombre.split("."):
        nodo = next((n for n in nodos if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                     and n.name == parte), None)
        if nodo is None:
            sys.exit(f"No encontré {nombre} en {ruta}")
        nodos = nodo.body
    return min([nodo.lineno] + [d.lineno for d in nodo.decorator_list]), nodo.end_lineno


def linea_de(ruta: str, texto: str, desde: int = 1) -> int:
    """Número de la primera línea (a partir de `desde`) que contiene ese texto."""
    for numero, linea in enumerate(leer(ruta).split("\n"), 1):
        if numero >= desde and texto in linea:
            return numero
    sys.exit(f"No encontré «{texto}» en {ruta}")


def codigo(ruta: str, nombre: str | None = None, desde: str | None = None, hasta: str | None = None) -> list:
    """Fragmento real del programa, con su archivo y sus números de línea.

    Se busca por el nombre de una función o clase, o entre dos textos (`desde` y `hasta`), así los números
    de línea siempre coinciden con el código aunque cambie."""
    if nombre:
        a, b = ubicar(ruta, nombre)
    else:
        a = linea_de(ruta, desde)
        b = linea_de(ruta, hasta, a)
    trozo = leer(ruta).split("\n")[a - 1:b]
    sangria = min((len(t) - len(t.lstrip(" ")) for t in trozo if t.strip()), default=0)
    trozo = [t[sangria:] for t in trozo]
    titulo = Paragraph(f'<font name="Codigo">{ruta}</font>  ·  líneas {a}–{b}', E["pie"])
    contenido = [titulo] + bloque_de_codigo(trozo, a, lexer_para(ruta))
    if len(trozo) <= 50:
        return [KeepTogether(contenido), Spacer(1, 10)]
    return contenido + [Spacer(1, 10)]


# ---------------------------------------------------------------------------
# Diagramas (dibujados con reportlab.graphics)
# ---------------------------------------------------------------------------

PALETA = {
    "azul": ("#EAF1FB", "#1F5FBF"),
    "morado": ("#F2ECF9", "#6A3FA0"),
    "amarillo": ("#FFF5DC", "#B04F00"),
    "verde": ("#E9F5EC", "#1E7B34"),
    "gris": ("#F1F3F5", "#5B6770"),
    "rojo": ("#FDECEC", "#C62828"),
    "nota": ("#FFFBE6", "#C9A227"),
}


def caja(d, x, y, w, h, lineas, color="gris", tam=8.0, alinear="middle", radio=6):
    fondo, borde = PALETA[color]
    d.add(Rect(x, y, w, h, rx=radio, ry=radio, fillColor=colors.HexColor(fondo),
               strokeColor=colors.HexColor(borde), strokeWidth=1))
    alto = tam * 1.32
    y0 = y + h / 2 + (len(lineas) - 1) * alto / 2 - tam * 0.34
    for i, linea in enumerate(lineas):
        fuente = "Texto-Negrita" if i == 0 else "Texto"
        if linea.startswith("`"):
            fuente, linea = "Codigo", linea[1:]
        xt = x + w / 2 if alinear == "middle" else x + 7
        d.add(String(xt, y0 - i * alto, linea, fontName=fuente, fontSize=tam,
                     fillColor=TINTA, textAnchor=alinear))


def flecha(d, x1, y1, x2, y2, color="#5B6770", discontinua=False):
    c = colors.HexColor(color)
    d.add(Line(x1, y1, x2, y2, strokeColor=c, strokeWidth=1.1, strokeDashArray=[3, 2] if discontinua else None))
    angulo = math.atan2(y2 - y1, x2 - x1)
    puntas = [x2, y2]
    for delta in (-0.42, 0.42):
        puntas += [x2 - 6.5 * math.cos(angulo + delta), y2 - 6.5 * math.sin(angulo + delta)]
    d.add(Polygon(puntas, fillColor=c, strokeColor=c, strokeWidth=0.5))


def rotulo(d, x, y, texto, tam=7.6, color="#5B6770", ancla="middle", fuente="Texto"):
    d.add(String(x, y, texto, fontName=fuente, fontSize=tam, fillColor=colors.HexColor(color), textAnchor=ancla))


def figura(d: Drawing, pie: str) -> list:
    d.hAlign = "CENTER"
    return [KeepTogether([d, Paragraph(md(pie), E["figura"])]), Spacer(1, 10)]


def diagrama_arquitectura() -> Drawing:
    d = Drawing(ANCHO, 262)
    apps = [
        ("App del paciente", "`escritorio/paciente.py", "computadora · tkinter", "azul"),
        ("App del cuidador", "`escritorio/cuidador.py", "computadora · tkinter", "azul"),
        ("App del paciente", "`movil/paciente/main.py", "celular · Flet", "morado"),
        ("App del cuidador", "`movil/cuidador/main.py", "celular · Flet", "morado"),
    ]
    w, separacion = 117, (ANCHO - 4 * 117) / 3
    for i, (titulo, archivo, plataforma, color) in enumerate(apps):
        x = i * (w + separacion)
        caja(d, x, 200, w, 56, [titulo, archivo, plataforma], color)
        flecha(d, x + w / 2, 200, 132 + i * 80, 170)
    caja(d, 92, 118, 320, 52, ["Núcleo: la clase Memoria", "`memoria/api.py",
                               "con fechas · avisos · qr · fotos · geo · privacidad"], "amarillo", 8.4)
    caja(d, 20, 8, 220, 60, ["Servidor de Memoria (internet)", "`servidor/  ·  Flask + SQLite",
                             "por memoria/servidor_remoto.py"], "verde")
    caja(d, 284, 8, 200, 60, ["Modo demostración", "`memoria/almacen_demo.py",
                              "archivo .memoria/demo.json"], "gris")
    flecha(d, 190, 118, 130, 68)
    flecha(d, 314, 118, 374, 68)
    rotulo(d, 152, 95, "con dirección en config.json", ancla="end")
    rotulo(d, 352, 95, "sin dirección o con MEMORIA_DEMO=1", ancla="start")
    return d


def diagrama_servidor() -> Drawing:
    d = Drawing(ANCHO, 190)
    d.add(Rect(0, 104, ANCHO, 84, rx=8, ry=8, fillColor=colors.HexColor("#F7F9FC"), strokeColor=None))
    d.add(Rect(0, 0, ANCHO, 84, rx=8, ry=8, fillColor=colors.HexColor("#F2F8F3"), strokeColor=None))
    rotulo(d, 8, 177, "EN EL CELULAR O LA COMPUTADORA", 7, "#5B6770", "start", "Texto-Negrita")
    rotulo(d, ANCHO - 8, 73, "EN EL SERVIDOR (PythonAnywhere o tu computadora)", 7, "#5B6770", "end", "Texto-Negrita")
    w = 150
    xs = [8, 177, 346]
    arriba = [["Pantalla", "botón «Ya lo hice»"], ["Memoria", "`marcar_hecho(...)"], ["servidor_remoto.py", "`requests + token"]]
    abajo = [["app.py (Flask)", "`/api/datos/guardar"], ["reglas.py", "¿esa cuenta puede?"], ["base_datos.py", "SQLite: memoria.db"]]
    for x, lineas in zip(xs, arriba):
        caja(d, x, 116, w, 46, lineas, "azul")
    for x, lineas in zip(xs, abajo):
        caja(d, x, 14, w, 46, lineas, "verde")
    flecha(d, 158, 139, 177, 139)
    flecha(d, 327, 139, 346, 139)
    flecha(d, 421, 116, 421, 92)
    d.add(Line(421, 92, 83, 92, strokeColor=SUAVE, strokeWidth=1.1))
    flecha(d, 83, 92, 83, 60)
    rotulo(d, 252, 96, "internet: petición en JSON con el token de la cuenta", 7.4, "#1B2733")
    flecha(d, 158, 37, 177, 37)
    flecha(d, 327, 37, 346, 37)
    return d


def diagrama_datos() -> Drawing:
    d = Drawing(ANCHO, 252)
    caja(d, 0, 106, 92, 40, ["SQLite", "tabla documentos"], "verde")
    ramas = [
        (190, 36, ["`cuidadores/{uid}", "nombre, teléfono, aviso"]),
        (142, 36, ["`vinculos/{codigo}", "códigos de 6 letras"]),
        (44, 80, ["`pacientes/{pid}", "nombre, foto, cuidadores,", "roles, dispositivoUid,",
                  "ubicación, batería, zona…"]),
    ]
    d.add(Line(92, 126, 105, 126, strokeColor=SUAVE, strokeWidth=1.1))
    d.add(Line(105, 84, 105, 208, strokeColor=SUAVE, strokeWidth=1.1))
    for y, h, lineas in ramas:
        caja(d, 118, y, 150, h, lineas, "azul" if "pacientes" in lineas[0] else "gris")
        flecha(d, 105, y + h / 2, 118, y + h / 2)
    subcolecciones = [
        ("familiares/{id}", "familia con foto (y su QR)"),
        ("medicamentos/{id}", "nombre, dosis, horarios, foto"),
        ("tomas/{id}", "pastillas marcadas como tomadas"),
        ("agenda/{id}", "actividades (comer, cenar…)"),
        ("hechos/{id}", "actividades marcadas como hechas"),
        ("alertas/{id}", "emergencia, zona y batería"),
        ("recorrido/{id}", "puntos de ubicación"),
        ("equipo/{uid}", "cuidadores y su rol"),
        ("bitacora/{id}", "notas del equipo"),
    ]
    d.add(Line(268, 84, 284, 84, strokeColor=SUAVE, strokeWidth=1.1))
    ys = [226 - i * 26 for i in range(len(subcolecciones))]
    d.add(Line(284, ys[-1] + 10, 284, ys[0] + 10, strokeColor=SUAVE, strokeWidth=1.1))
    for y, (nombre, texto) in zip(ys, subcolecciones):
        fondo, borde = PALETA["morado"]
        d.add(Rect(300, y, ANCHO - 300, 20, rx=5, ry=5, fillColor=colors.HexColor(fondo),
                   strokeColor=colors.HexColor(borde), strokeWidth=0.8))
        rotulo(d, 307, y + 6.5, nombre, 7.6, "#1B2733", "start", "Codigo")
        ancho = pdfmetrics.stringWidth(nombre, "Codigo", 7.6)
        rotulo(d, 307 + ancho + 6, y + 6.5, "— " + texto, 7.4, "#5B6770", "start")
        flecha(d, 284, y + 10, 300, y + 10)
    return d


def diagrama_dosis() -> Drawing:
    d = Drawing(ANCHO, 128)
    x0, x1, xh, xt = 6, ANCHO - 6, 190, 318

    def barra(x, y, w, color, titulo, texto):
        d.add(Rect(x, y, w, 24, rx=4, ry=4, fillColor=colors.HexColor(color), strokeColor=None))
        rotulo(d, x + w / 2, y + 8.5, f"{titulo}  ·  {texto}", 7.8, "#FFFFFF", "middle", "Texto-Negrita")

    barra(x0, 88, x1 - x0, "#1E7B34", "tomada", "si ya existe la toma de hoy, gana siempre")
    barra(x0, 50, xh - x0, "#7A8691", "pendiente", "todavía no es la hora")
    barra(xh, 50, xt - xh, "#E07B00", "toca", "ya es hora")
    barra(xt, 50, x1 - xt, "#C62828", "olvidada", "30 min sin confirmar")
    flecha(d, x0, 34, x1, 34, "#1B2733")
    for x, texto in ((xh, "08:00  (hora de la dosis)"), (xt, "08:30  (+ MINUTOS_TOLERANCIA_PASTILLA)")):
        d.add(Line(x, 29, x, 39, strokeColor=TINTA, strokeWidth=1.2))
        rotulo(d, x, 16, texto, 7.6, "#1B2733")
    rotulo(d, x1, 2, "tiempo →", 7.4, ancla="end")
    return d


def diagrama_tareas() -> Drawing:
    d = Drawing(ANCHO, 156)
    for y, titulo, color in ((84, "HILO PRINCIPAL  (la ventana de tkinter)", "#EAF1FB"),
                             (8, "HILO DE TRABAJO  (threading.Thread)", "#F2ECF9")):
        d.add(Rect(0, y, ANCHO, 64, rx=6, ry=6, fillColor=colors.HexColor(color), strokeColor=None))
        rotulo(d, 8, y + 53, titulo, 7, "#5B6770", "start", "Texto-Negrita")
    caja(d, 8, 94, 128, 32, ["1. lanzar(funcion,", "al_terminar)"], "azul", 7.6)
    caja(d, 92, 18, 140, 32, ["2. resultado = funcion()", "petición al servidor"], "morado", 7.6)
    caja(d, 250, 18, 150, 32, ["3. cola.put((al_terminar,", "resultado))"], "morado", 7.6)
    caja(d, 290, 94, 100, 32, ["4. _revisar()", "cada 100 ms"], "azul", 7.6)
    caja(d, 404, 94, 100, 32, ["5. al_terminar(", "resultado) dibuja"], "azul", 7.6)
    flecha(d, 100, 94, 130, 50)
    flecha(d, 232, 34, 250, 34)
    flecha(d, 340, 50, 340, 94)
    flecha(d, 390, 110, 404, 110)
    rotulo(d, 212, 130, "mientras tanto la ventana sigue respondiendo", 7.4, "#1F5FBF")
    return d


def diagrama_secuencia(actores, mensajes, paso=25) -> Drawing:
    n = len(actores)
    xs = [ANCHO / n * (i + 0.5) for i in range(n)]
    alto = 46 + paso * len(mensajes)
    d = Drawing(ANCHO, alto)
    arriba = alto - 28
    ancho_actor = min(118, ANCHO / n - 10)
    for x, (nombre, color) in zip(xs, actores):
        d.add(Line(x, arriba, x, 4, strokeColor=colors.HexColor("#B8C1CA"), strokeWidth=0.8, strokeDashArray=[2, 2]))
        caja(d, x - ancho_actor / 2, arriba, ancho_actor, 24, [nombre], color, 8.2)
    y = arriba - 18
    for i, (de, a, texto, *opciones) in enumerate(mensajes, 1):
        etiqueta = f"{i}. {texto}"
        if de == a:
            ancho = pdfmetrics.stringWidth(etiqueta, "Texto", 7.4) + 12
            x = min(max(xs[de] - ancho / 2, 0), ANCHO - ancho)
            fondo, borde = PALETA["nota"]
            d.add(Rect(x, y - 7, ancho, 15, rx=3, ry=3, fillColor=colors.HexColor(fondo),
                       strokeColor=colors.HexColor(borde), strokeWidth=0.6))
            rotulo(d, x + ancho / 2, y - 2.5, etiqueta, 7.4, "#1B2733")
        else:
            flecha(d, xs[de], y - 4, xs[a], y - 4, "#1B2733", "discontinua" in opciones)
            rotulo(d, (xs[de] + xs[a]) / 2, y, etiqueta, 7.4, "#1B2733")
        y -= paso
    return d


ACTORES = [("App del cuidador", "azul"), ("Servidor de Memoria", "verde"), ("App del paciente", "morado")]


def diagrama_vincular() -> Drawing:
    return diagrama_secuencia(ACTORES, [
        (0, 1, "crear_codigo(): guarda vinculos/ABC234 (vence en 24 h)"),
        (0, 2, "el cuidador le dicta o escribe el código ABC234", "discontinua"),
        (2, 1, "entrar_anonima(): cuenta sin correo ni contraseña"),
        (2, 1, "_leer_codigo(): ¿existe?, ¿es de este tipo?, ¿vigente?"),
        (2, 1, "guarda dispositivoUid en pacientes/{pid}"),
        (1, 1, "reglas.py revisa el código antes de aceptar"),
        (2, 2, "sesion_paciente.json recuerda el paciente_id"),
    ])


def diagrama_emergencia() -> Drawing:
    return diagrama_secuencia(ACTORES, [
        (2, 2, "mantiene presionado el botón 2.5 s"),
        (2, 1, "pedir_ayuda(): agrega alertas/{id} con su ubicación"),
        (2, 2, "además abre la llamada a su contacto principal"),
        (0, 1, "cada 10 s: alertas_nuevas()"),
        (0, 0, "ventana roja, sonido y voz (o vibración)"),
        (0, 1, "marcar_alerta_atendida()"),
    ])


def diagrama_bateria() -> Drawing:
    return diagrama_secuencia(ACTORES, [
        (2, 2, "cada 30 s lee la batería: 14%"),
        (2, 2, "reportar_ubicacion(): revisa zona y batería"),
        (2, 1, "guarda la ubicación y crea alertas/{id} tipo «bateria»"),
        (2, 2, "aviso grande: «Carga tu celular»"),
        (0, 1, "cada 10 s: alertas_nuevas()"),
        (0, 0, "aviso: tiene poca batería, con su ubicación"),
    ])


def diagrama_rutas() -> Drawing:
    d = Drawing(ANCHO, 116)
    caja(d, 0, 38, 130, 44, ["page.route", '`"/familia/ana"'], "amarillo", 8.6)
    flecha(d, 136, 60, 202, 60)
    rotulo(d, 169, 66, "mostrar_ruta()", 7.4, "#1B2733", fuente="Codigo")
    pantallas = [(8, "vista_inicio()", "azul"), (36, "vista_familia()", "azul"), (64, "vista_ficha(\"ana\")", "morado")]
    for i, (y, nombre, color) in enumerate(pantallas):
        x = 210 + i * 16
        fondo, borde = PALETA[color]
        d.add(Rect(x, y, 170, 44, rx=6, ry=6, fillColor=colors.HexColor(fondo),
                   strokeColor=colors.HexColor(borde), strokeWidth=1))
        rotulo(d, x + 8, y + (30 if i == 2 else 10), nombre, 8, "#1B2733", "start", "Codigo")
    rotulo(d, 420, 86, "page.views", 8.4, "#1B2733", "start", "Codigo")
    rotulo(d, 420, 74, "la pila de pantallas:", 7.6, ancla="start")
    rotulo(d, 420, 63, "la de arriba es la visible.", 7.6, ancla="start")
    rotulo(d, 420, 44, "Atrás (al_volver) quita", 7.6, ancla="start")
    rotulo(d, 420, 33, "la de arriba.", 7.6, ancla="start")
    return d


def diagrama_arranque() -> Drawing:
    d = Drawing(ANCHO, 100)
    w = 112
    xs = [0, 130, 260, 390]
    caja(d, xs[0], 58, w, 38, ["¿Hay sesión?", "`cuidador_con_sesion"], "amarillo", 7.8)
    caja(d, xs[1], 58, w, 38, ["¿Aceptó el aviso?", "`aviso_pendiente()"], "amarillo", 7.8)
    caja(d, xs[2], 58, w, 38, ["¿Cuida a alguien?", "`mis_pacientes()"], "amarillo", 7.8)
    caja(d, xs[3], 62, ANCHO - xs[3], 30, ["`pantalla_principal"], "verde", 7.8)
    for x, nombre in zip(xs[:3], ["`pantalla_login", "`pantalla_aviso", "`pantalla_bienvenida"]):
        caja(d, x, 2, w, 30, [nombre], "azul", 7.8)
        flecha(d, x + w / 2, 58, x + w / 2, 32)
        rotulo(d, x + w / 2 + 6, 42, "no", 7.6, "#1B2733", "start", "Texto-Negrita")
    for x in xs[:3]:
        flecha(d, x + w, 77, x + 130, 77)
        rotulo(d, x + w + 9, 81, "sí", 7.6, "#1B2733", "middle", "Texto-Negrita")
    return d


# ---------------------------------------------------------------------------
# Capítulos
# ---------------------------------------------------------------------------

def antes_de_empezar() -> list:
    H = h1("Antes de empezar")
    H += p(
        "Esta guía explica, archivo por archivo, el programa **Memoria** en su versión de Python. Está "
        "pensada para que entiendas la lógica, puedas modificarla y sigas el proyecto por tu cuenta.",
        "**Todo el programa está escrito en Python 3.12:** la base de datos (el servidor de la carpeta "
        "`servidor/`), el núcleo de datos, las dos apps de computadora (con tkinter) y las dos apps de celular "
        "(con Flet). Incluso este PDF lo genera un programa en Python, `docs/generar_pdf.py`. Lo único que no es "
        "Python son archivos de configuración (`config.json`, `pyproject.toml`, `requirements.txt`).",
    )
    H += h3("Cómo está organizada")
    H += vinetas([
        "**Capítulos 1 a 10:** la explicación. Empieza por la idea general, sigue con el núcleo "
        "(`memoria/`) y la base de datos (`servidor/`), y termina con las apps de computadora y de celular, los "
        "flujos completos y cómo ejecutar todo.",
        "**Apéndice:** el código completo de todos los archivos, con números de línea y colores, en el "
        "orden en que conviene leerlo.",
        f"Cuando veas algo como `memoria/api.py:{linea_de('memoria/api.py', 'def reportar_ubicacion')}`, significa "
        "*archivo* `memoria/api.py`*, esa línea*. Búscalo en el apéndice o en tu editor (en VS Code: Ctrl+P y "
        "escribe el nombre del archivo, dos puntos y el número).",
        "Los fragmentos de código de los capítulos son copias exactas del programa, con sus números de "
        "línea reales.",
    ])
    H += h3("Recuadros")
    H += nota("idea", "Idea clave", "Lo más importante de cada tema.")
    H += nota("ojo", "Ojo", "Detalles que se olvidan fácilmente o errores comunes.")
    H += nota("practica", "Para practicar", "Cambios pequeños que puedes hacer tú para aprender.")
    H += h3("Orden recomendado de lectura")
    H += vinetas([
        "`memoria/modelos.py`: qué datos existen. Es el mapa del proyecto.",
        "`memoria/config.py`: los ajustes generales.",
        "`memoria/fechas.py`: fechas en español y el cálculo de las pastillas y actividades del día.",
        "`memoria/api.py`: la clase `Memoria`, con todo lo que se puede hacer.",
        "`servidor/`: la base de datos en Python (empieza por `base_datos.py` y `reglas.py`).",
        "`escritorio/paciente.py` (la app más sencilla) y luego `escritorio/cuidador.py`.",
        "`movil/paciente/main.py` y `movil/cuidador/main.py`: lo mismo, pero en el celular.",
    ], numeradas=True)
    return H


def capitulo_1(archivos: list[str]) -> list:
    H = h1("1. Qué hace el programa")
    H += p("Memoria son **dos aplicaciones** que trabajan juntas:")
    H += vinetas([
        "**Memoria (paciente):** para la persona con Alzheimer. Pantallas muy simples, letra grande y voz: "
        "fecha y hora siempre visibles, *Mi familia* (fotos y quién es cada quien), *Mis pastillas* con la foto de "
        "cada una, *Mi día* (su agenda, con «Ya lo hice»), *¿Dónde estoy?*, un botón para llamar a su contacto "
        "principal y un **botón de emergencia** que se mantiene presionado. En el celular, además, comparte su "
        "ubicación y avisa cuando la batería está por acabarse.",
        "**Memoria Cuidador:** para familiares, médicos y vecinos. Muestra en un mapa dónde está la persona, su "
        "recorrido y su zona segura, recibe las alertas, organiza la agenda y las medicinas (y marca o desmarca lo "
        "que ya se hizo), guarda a la familia con foto y código QR, maneja el equipo de cuidado (con roles), una "
        "bitácora de notas y un reporte semanal para el médico.",
    ])
    H += p("Cada app existe en dos versiones, así que en total hay **cuatro programas**. Todos usan el mismo "
           "núcleo y los mismos datos:")
    H += tabla(["App", "Dispositivo", "Pantallas con", "Cómo se abre"], [
        ["Paciente", "Computadora", "tkinter", "`python -m escritorio.paciente`"],
        ["Cuidador", "Computadora", "tkinter + tkintermapview", "`python -m escritorio.cuidador`"],
        ["Paciente", "Celular (Android / iPhone)", "Flet", "`flet run movil/paciente/main.py`"],
        ["Cuidador", "Celular (Android / iPhone)", "Flet + flet-map", "`flet run movil/cuidador/main.py`"],
    ], [60, 110, 110, 180])

    H += h2("1.1 La arquitectura")
    H += p("La idea más importante del proyecto: un **núcleo** en Python puro (la carpeta `memoria/`) sabe "
           "hacer todo con los datos, y las cuatro interfaces solo dibujan pantallas y le piden cosas a ese "
           "núcleo. Los datos se guardan en el **servidor de Memoria** (`servidor/`), también en Python.")
    H += figura(diagrama_arquitectura(), "Las cuatro apps usan la clase `Memoria`; ella decide si guarda en el "
                                         "servidor o en un archivo local.")
    H += nota("idea", "La regla de oro",
              "Las pantallas **nunca** hablan con la base de datos directamente. Siempre llaman a un método de la "
              "clase `Memoria`, por ejemplo `memoria.registrar_toma(...)`. Gracias a eso, cambiar Firebase por el "
              "servidor en Python solo tocó el núcleo: las cuatro apps siguieron funcionando igual.")
    H += p(
        "El núcleo puede guardar los datos en dos lugares. Con la dirección del servidor en `config.json` usa el "
        "**servidor de Memoria**: así el celular del paciente y la computadora del cuidador ven lo mismo desde "
        "cualquier lugar. Sin dirección funciona en **modo demostración**: guarda todo en un archivo de la "
        "computadora, con datos de ejemplo, sin internet.",
        "Antes, las apps de Python usaban Firebase (un servicio de Google). Ahora la base de datos es propia y está "
        "en Python. Las apps de Expo (la carpeta `memoria-app`) siguen con Firebase, separadas.",
    )

    H += h2("1.2 Mapa de archivos")
    total = sum(numero_de_lineas(a) for a in archivos if a.endswith(".py"))
    H += p(f"Estos son todos los archivos del programa ({len(archivos)} en total, {total:,} líneas de Python). "
           "La descripción es la primera frase del comentario con que empieza cada archivo.")
    H += tabla(["Archivo", "Líneas", "Para qué sirve"],
               [[f"`{a}`", numero_de_lineas(a), descripcion(a)] for a in archivos], [150, 42, 290])

    H += h2("1.3 Librerías externas")
    H += tabla(["Librería", "Para qué se usa", "Dónde"], [
        ["`flask`", "El servidor web: recibe las peticiones de las apps y contesta en JSON.", "`servidor/app.py`"],
        ["`sqlite3`", "La base de datos en un archivo. Viene incluida con Python.", "`servidor/base_datos.py`"],
        ["`requests`", "Que las apps le pidan cosas al servidor por internet (peticiones HTTP).",
         "`memoria/servidor_remoto.py`"],
        ["`qrcode`", "Calcular la cuadrícula de los códigos QR.", "`memoria/qr.py`"],
        ["`pillow` (PIL)", "Recortar y reducir fotos; armar las tarjetas para imprimir.",
         "`memoria/fotos.py`, `escritorio/utilidades.py`"],
        ["`reportlab`", "Armar el reporte semanal en PDF (y este PDF).", "`memoria/reporte.py`"],
        ["`tkinter`", "Ventanas de computadora. Viene incluida con Python.", "`escritorio/`"],
        ["`tkintermapview`", "Mapa de OpenStreetMap dentro de una ventana de tkinter.", "`escritorio/cuidador.py`"],
        ["`pyttsx3`", "Leer textos en voz alta con las voces de Windows.", "`escritorio/utilidades.py`"],
        ["`flet`", "Pantallas de celular (por dentro usa Flutter, de Google).", "`movil/`"],
        ["`flet-map`", "El mapa de la app del cuidador en el celular.", "`movil/cuidador/main.py`"],
        ["`flet-geolocator`", "El GPS del celular del paciente.", "`movil/paciente/main.py`"],
    ], [90, 230, 160])
    H += p("Las versiones exactas están en `requirements.txt` (computadora y servidor) y en el `pyproject.toml` de "
           "cada app de celular.")
    return H


def capitulo_2() -> list:
    H = h1("2. Conceptos de Python que vas a ver")
    H += p("Este capítulo repasa las herramientas de Python que más se repiten en el proyecto. Si alguna ya la "
           "conoces, sáltala.")

    H += h2("2.1 Paquetes, módulos e imports")
    H += p(
        "Cada archivo `.py` es un **módulo**. Una carpeta con un archivo `__init__.py` es un **paquete**: por "
        "eso se puede escribir `from memoria.api import Memoria`. Dentro del mismo paquete se usan imports "
        "relativos con punto: en `memoria/api.py`, `from .config import MODO_DEMO` significa *del módulo "
        "config de esta misma carpeta*.",
        "Las apps de computadora y el servidor se abren con `-m` desde la carpeta `memoria-python` "
        "(`python -m escritorio.paciente`, `python -m servidor`). Así Python usa esa carpeta como punto de partida "
        "y encuentra los paquetes. Las apps de celular no son paquetes: al inicio agregan la carpeta correcta a "
        "`sys.path` (lo verás en `movil/comun.py`).",
    )

    H += h2("2.2 Los datos son diccionarios")
    H += p("Todos los datos viajan como diccionarios normales. En `memoria/modelos.py` hay clases `TypedDict` "
           "que **solo documentan** qué campos tiene cada tipo de dato: no cambian cómo corre el programa, pero "
           "ayudan a que el editor te sugiera los nombres. Cuando viajan por internet, los diccionarios se "
           "convierten en texto **JSON**, que se ve casi igual.")
    H += ejemplo('''
familiar = {"nombre": "Ana", "parentesco": "Hija", "edad": 45}
familiar["nombre"]            # 'Ana'
familiar.get("telefono")      # None si no existe (sin error)
familiar.get("notas", "")     # '' como valor por defecto
''')

    H += h2("2.3 Clases, self y herencia")
    H += p(
        "Una **clase** junta datos y funciones. `Memoria` es una clase: cada app crea **un objeto** con "
        "`Memoria(\"paciente\")` y luego llama a sus métodos. Dentro de un método, `self` es ese objeto: "
        "`self.db` es la base de datos de *ese* objeto.",
        "Las ventanas de computadora usan **herencia**: `class AppPaciente(tk.Tk)` significa que `AppPaciente` "
        "*es* una ventana de tkinter con cosas extra. En su `__init__` llama primero a `super().__init__()` "
        "para que tkinter prepare la ventana, y después agrega lo suyo.",
    )

    H += h2("2.4 Propiedades (@property)")
    H += p("Un método marcado con `@property` se usa como si fuera un dato, sin paréntesis. En `Memoria`, `uid` "
           "y `paciente_id` son propiedades: escribes `memoria.paciente_id` y por dentro se calcula según la app "
           f"(`memoria/api.py:{linea_de('memoria/api.py', 'def paciente_id')}`).")

    H += h2("2.5 Funciones dentro de funciones")
    H += p("Es muy común en las pantallas. Una función interna puede usar las variables de la función que la "
           "contiene (a eso se le llama *closure*). Ejemplo real de la app del paciente:")
    H += codigo("escritorio/paciente.py", "AppPaciente.arrancar")
    H += p("`listo` se define dentro de `arrancar` y recuerda todo lo que había ahí. Se le pasa a `Tareas` para "
           "que la llame cuando el servidor responda con el paciente.")

    H += h2("2.6 lambda y el truco d=d")
    H += p("`lambda` crea una función pequeña de una línea: `lambda: self.mostrar(self.pantalla_familia)` es *una "
           "función que, cuando alguien la llame, mostrará la familia*. Se usa para decirle a un botón qué hacer "
           "**después**, cuando lo presionen.")
    H += nota("ojo", "El truco lambda d=d",
              "Dentro de un `for`, una lambda recuerda la **variable**, no el valor que tenía en ese momento: al "
              "final, todas verían el último elemento de la lista. Por eso en el código aparece "
              f"`lambda d=d: ...` (`escritorio/paciente.py:{linea_de('escritorio/paciente.py', 'lambda d=d:')}`) o "
              f"`lambda a=alerta: ...` (`escritorio/cuidador.py:{linea_de('escritorio/cuidador.py', 'lambda a=alerta:')}`): "
              "el valor por defecto se calcula en ese momento, y cada botón se queda con el suyo.")

    H += h2("2.7 Errores con try / except")
    H += p("Cuando algo falla, Python lanza una **excepción**. El núcleo define la suya, `ErrorMemoria`, siempre "
           "con un mensaje en español listo para mostrarse en pantalla (el servidor tiene otra, `ErrorServidor`, "
           "que además lleva el código HTTP). Las pantallas la atrapan con `try / except` y muestran el texto:")
    H += ejemplo('''
try:
    memoria.iniciar_sesion(correo, contrasena)
except ErrorMemoria as error:
    print(error)   # 'Correo o contraseña incorrectos.'
''')

    H += h2("2.8 Hilos y colas (computadora)")
    H += p("Una petición a internet puede tardar uno o dos segundos. Si la ventana la espera, se “congela”. La "
           "solución en tkinter es hacer la petición en **otro hilo** (`threading.Thread`) y pasar el resultado "
           "por una **cola** (`queue.Queue`). Se explica con detalle en el capítulo 6 (clase `Tareas`).")

    H += h2("2.9 async y await (celular)")
    H += p("Flet usa **programación asíncrona**. Una función `async def` puede pausarse con `await` mientras "
           "espera algo, y mientras tanto la pantalla sigue respondiendo. Las piezas que verás:")
    H += vinetas([
        "`await asyncio.sleep(30)`: esperar 30 segundos sin bloquear nada.",
        "`await asyncio.to_thread(funcion, ...)`: correr una función normal (por ejemplo, una petición al "
        "servidor) en otro hilo y esperar su resultado. En el proyecto se llama `en_hilo` (`movil/comun.py`).",
        "`await asyncio.gather(a, b, c)`: hacer varias peticiones **al mismo tiempo** y esperar a que terminen "
        "todas.",
        "`page.run_task(funcion)`: lanzar una tarea que corre en paralelo, como el bucle que revisa la batería "
        "y manda la ubicación.",
    ])

    H += h2("2.10 Otras cosas útiles")
    H += tabla(["Qué", "Ejemplo del proyecto", "Qué significa"], [
        ["Pistas de tipo", "`def familiar(self, pid: str, familiar_id: str) -> dict | None`",
         "Recibe textos y devuelve un diccionario o `None`. Python no las revisa al correr: son documentación."],
        ["f-strings", "`f\"pacientes/{pid}/familiares\"`", "Texto con valores insertados entre llaves."],
        ["Listas por comprensión", "`[c for c in cuidadores if roles.get(c) == \"familiar\"]`",
         "Crear una lista transformando y filtrando otra, en una línea."],
        ["`next(..., None)`", "`next((p for p in pacientes if p[\"id\"] == pid), None)`",
         "El primer elemento que cumple la condición, o `None` si no hay ninguno."],
        ["Desempacar", "`*padres, ultimo = campo.split(\".\")`",
         "`ultimo` recibe el último pedazo y `padres` todos los anteriores."],
        ["`with`", "`with db.transaccion() as con:`",
         "Abre algo y se asegura de cerrarlo al final, aunque haya un error."],
        ["Guion bajo en números", "`600_000`", "Es 600000; el guion bajo solo ayuda a leerlo."],
    ], [90, 210, 180])
    return H


def capitulo_3() -> list:
    H = h1("3. El núcleo, parte 1: datos y utilidades")
    H += p("La carpeta `memoria/` no tiene pantallas: solo datos y lógica. Por eso la usan igual la computadora y "
           "el celular. En este capítulo están las piezas pequeñas; en el 4, la base de datos; y en el 5, la "
           "clase `Memoria`, que lo une todo.")

    H += h2("3.1 config.py: los ajustes")
    H += p("Se ejecuta una sola vez, la primera vez que algún archivo lo importa. Lee `config.json` (primero junto "
           "al paquete, que es como viaja dentro de la app del celular, y después en la raíz del proyecto) y decide "
           "si el programa usa el servidor o el modo demostración:")
    H += codigo("memoria/config.py", desde="SERVIDOR_URL: str", hasta="CARPETA_DATOS = ")
    H += p("Es decir: hay modo demostración si la variable de entorno `MEMORIA_DEMO` vale `1` **o** si no hay "
           "dirección de servidor. `CARPETA_DATOS` es donde se guardan la sesión y la base de datos de "
           "demostración: en la computadora, la carpeta `.memoria` de tu usuario; en el celular, la carpeta privada "
           "que Flet le da a la app.")
    H += tabla(["Constante", "Valor", "Para qué"], [
        ["`NUMERO_EMERGENCIA`", "`\"911\"`", "Número de emergencias en México (pantalla de ayuda)."],
        ["`MINUTOS_TOLERANCIA_PASTILLA`", "`30`", "Minutos sin confirmar después de los cuales una dosis "
                                                  "cuenta como olvidada."],
        ["`HORAS_VIGENCIA_CODIGO`", "`24`", "Los códigos para vincular o invitar vencen en 24 horas."],
        ["`SEGUNDOS_ACTUALIZACION`", "`10`", "Cada cuánto la app del cuidador revisa alertas y ubicación."],
        ["`BATERIA_BAJA` / `BATERIA_CRITICA`", "`0.15` / `0.05`", "Con 15% y con 5% de batería se manda la "
                                                                  "ubicación y se avisa al equipo."],
        ["`BATERIA_RECUPERADA`", "`0.25`", "Al cargar arriba de 25%, se reinician los avisos de batería."],
        ["`MINUTOS_SIN_UBICACION`", "`30`", "Más tiempo sin ubicación: se avisa que el celular puede estar "
                                            "apagado o sin señal."],
        ["`RADIO_ZONA_PREDETERMINADO`", "`300`", "Metros de la zona segura alrededor de la casa."],
    ], [150, 70, 260])
    H += nota("ojo", "No bajes demasiado SEGUNDOS_ACTUALIZACION",
              "Cada revisión del cuidador son unas 5 peticiones al servidor. Con 10 segundos son unas 30 por minuto "
              "por cada app abierta, algo que el servidor gratuito aguanta bien; con 1 segundo serían 300.")

    H += h2("3.2 modelos.py: la forma de los datos")
    H += p("Es el **mapa del proyecto**: describe cada tipo de dato. Todos los documentos leídos de la base de "
           "datos traen además su `id`.")
    H += tabla(["Dato", "Campos principales", "Dónde vive"], [
        ["Paciente", "`nombre`, `foto`, `telefono`, `contactoPrincipal`, `numeroEmergencia`, `cuidadores`, "
                     "`roles` (cuenta → rol), `dispositivoUid`, `ubicacion`, `bateria`, `zonaSegura`, `domicilio`, "
                     "`fueraDeZona`, `avisoBateria`, `consentimiento`", "`pacientes/{pid}`"],
        ["Familiar", "`nombre`, `parentesco`, `edad`, `telefono`, `notas`, `foto`", "`…/familiares`"],
        ["Medicamento", "`nombre`, `dosis`, `horarios` (`[\"08:00\", \"20:00\"]`), `indicaciones`, `foto`, "
                        "`activo`", "`…/medicamentos`"],
        ["Toma", "`medicamentoId`, `fecha`, `hora`, `tomadaEn`, `marcadaPor`", "`…/tomas`"],
        ["Evento", "`titulo`, `hora`, `repetir` (`\"diario\"` o `\"unaVez\"`), `fecha`, `icono`, `notas`",
         "`…/agenda`"],
        ["Hecho", "`eventoId`, `fecha`, `hechoEn`, `marcadoPor`", "`…/hechos`"],
        ["Alerta", "`tipo` (emergencia, zona, bateria, bateria_critica), `ts`, `ubicacion`, `atendida`, "
                   "`atendidaPor`", "`…/alertas`"],
        ["Miembro", "`nombre`, `telefono`, `rol`", "`…/equipo`"],
        ["Nota", "`texto`, `autor`, `autorUid`, `ts`", "`…/bitacora`"],
    ], [70, 300, 110])
    H += p("Hay tres formatos de tiempo:")
    H += vinetas([
        "**Momentos:** milisegundos desde 1970 (por ejemplo `1762790520000`), como `Date.now()` en JavaScript. "
        "Campos `ts`, `tomadaEn` y `hechoEn`.",
        "**Días:** texto `\"AAAA-MM-DD\"`, por ejemplo `\"2026-11-12\"`.",
        "**Horas:** texto `\"HH:MM\"` en formato de 24 horas, por ejemplo `\"08:00\"` o `\"20:30\"`.",
    ])
    H += p("También define los **roles** del equipo de cuidado (esta tabla sale directamente de `ROLES`):")
    H += tabla(["Rol", "Nombre en pantalla", "Qué puede hacer"],
               [[f"`{valor}`", nombre, texto] for valor, nombre, texto in modelos.ROLES], [70, 110, 300])
    H += p("Y `TIPOS_ALERTA`, lo que dice cada alerta (también sale del código):")
    H += tabla(["Tipo", "Se muestra como", "Detalle"],
               [[f"`{tipo}`", f"María {texto}", modelos.DETALLE_ALERTA[tipo]]
                for tipo, (_, texto) in modelos.TIPOS_ALERTA.items()], [90, 170, 220])

    H += h2("3.3 fechas.py: el tiempo en español")
    H += p("Python puede escribir fechas en español usando el idioma de la computadora, pero eso cambia de una "
           "máquina a otra. Por eso este módulo tiene sus propias listas de días y meses. Los resultados de esta "
           "tabla los calculó el propio módulo al generar el PDF:")
    momento = datetime(2026, 11, 10, 10, 42)
    ms = int(momento.timestamp() * 1000)
    H += tabla(["Función", "Con…", "Devuelve"], [
        ["`fecha_larga(fecha)`", "martes 10/11/2026", f"`{fechas.fecha_larga(momento)!r}`"],
        ["`hora_amigable(hora)`", "`\"14:30\"`", f"`{fechas.hora_amigable('14:30')!r}`"],
        ["`hora_hablada(fecha)`", "las 10:42", f"`{fechas.hora_hablada(momento)!r}`"],
        ["`normalizar_hora(texto)`", "`\"8:00\"` / `\"25:00\"`",
         f"`{fechas.normalizar_hora('8:00')!r}` / `{fechas.normalizar_hora('25:00')!r}`"],
        ["`hace_cuanto(ms, ahora)`", "5 minutos antes", f"`{fechas.hace_cuanto(ms - 5 * 60_000, ms)!r}`"],
        ["`id_toma(fecha, med, hora)`", "`\"2026-11-10\"`, `\"donepezilo\"`, `\"08:00\"`",
         f"`{fechas.id_toma('2026-11-10', 'donepezilo', '08:00')!r}`"],
        ["`id_hecho(fecha, evento)`", "`\"2026-11-10\"`, `\"cena\"`", f"`{fechas.id_hecho('2026-11-10', 'cena')!r}`"],
    ], [140, 150, 190])
    H += h3("dosis_del_dia: ¿qué pastillas tocan hoy?")
    H += p("Recibe los medicamentos y las tomas de hoy, recorre **cada medicamento y cada uno de sus horarios** y "
           "decide el estado de esa dosis:")
    H += figura(diagrama_dosis(), "Estados de una dosis de las 08:00. Si ya existe la toma, es “tomada” sin "
                                  "importar la hora.")
    H += codigo("memoria/fechas.py", "dosis_del_dia")
    H += nota("idea", "¿Por qué un ID predecible?",
              "El ID de cada toma se arma con la fecha, la medicina y la hora. Si la marcan dos veces (la persona y "
              "su cuidador, por ejemplo), se escribe **el mismo documento** y no se duplica. Para desmarcar basta "
              "con borrar ese documento.")
    H += h3("actividades_del_dia: lo mismo, para la agenda")
    H += p("Comer, cenar, bañarse… también se marcan. Las marcas van en la colección `hechos`, con el mismo truco del "
           "ID predecible:")
    H += codigo("memoria/fechas.py", "actividades_del_dia")
    H += p("El estado `ahora` (de media hora antes a media hora después) es cuando la app del paciente muestra el "
           "botón «Ya lo hice».")

    H += h2("3.4 geo.py: distancias, zona segura y enlaces")
    H += p("`distancia_metros` calcula la distancia entre dos coordenadas con la **fórmula del haversine**, que "
           "toma en cuenta que la Tierra es redonda. Se usa para el recorrido, para la zona segura y para "
           "«¿Dónde estoy?». `puntos_de_circulo` dibuja la zona segura en el mapa de la computadora como un "
           "polígono de 48 lados. Y hay enlaces que abren otras apps:")
    H += codigo("memoria/geo.py", desde="def url_como_llegar", hasta="return f\"https://wa.me/")
    H += p("WhatsApp pide el número con la lada del país (52 para México): `numero_para_whatsapp` la agrega si el "
           "teléfono tiene 10 dígitos. El mensaje ya va escrito; solo falta tocar *Enviar*.")

    H += h2("3.5 avisos.py: zona segura, batería y celular sin señal")
    H += p("Son funciones puras (no leen ni guardan nada), así se pueden probar fácilmente. La de la batería "
           "recuerda qué aviso ya se mandó, para no repetirlo cada 2 minutos:")
    H += codigo("memoria/avisos.py", "revisar_bateria")
    H += p("`fuera_de_zona` compara la distancia con el radio de la zona, `minutos_sin_ubicacion` dice si el "
           "celular lleva más de 30 minutos sin mandar su posición y `distancia_a_casa` alimenta la pantalla "
           "«¿Dónde estoy?».")

    H += h2("3.6 qr.py: los códigos QR")
    H += tabla(["Función", "Contenido del QR", "Para qué"], [
        ["`qr_de_familiar(\"abc123\")`", f"`{qr.qr_de_familiar('abc123')}`",
         "Tarjeta de un familiar: al escanearla, se abre su ficha."],
        ["`qr_de_vinculo(\"ABC234\")`", f"`{qr.qr_de_vinculo('ABC234')}`", "Vincular el celular del paciente."],
        ["`texto_identificacion(paciente)`", "Texto simple: nombre, «Tengo Alzheimer…» y a quién llamar",
         "Tarjeta o pulsera para quien encuentre a la persona perdida."],
    ], [140, 180, 160])
    H += codigo("memoria/qr.py", "texto_identificacion")
    H += nota("idea", "Dos tipos de QR, dos ideas de privacidad",
              "El QR de un familiar **solo lleva su ID**: sus datos están protegidos en el servidor. El de "
              "identificación es lo contrario: texto simple que **cualquier** celular lee sin la app ni internet, "
              "porque está pensado para un desconocido que ayuda. Por eso no lleva el domicilio, solo a quién llamar.")

    H += h2("3.7 fotos.py, sesion.py y privacidad.py")
    H += vinetas([
        "**fotos.py:** las fotos se guardan como texto (JPEG en base64) dentro del documento. `preparar_foto` las "
        "recorta en cuadrado, las reduce a 480 píxeles y las guarda con calidad 60 (unos 30 a 60 KB).",
        "**sesion.py:** lo que cada app recuerda al cerrarse (la cuenta con su token y el paciente), en "
        "`sesion_paciente.json` y `sesion_cuidador.json`.",
        "**privacidad.py:** el aviso de privacidad completo (`aviso_completo`) y su resumen en frases sencillas para "
        "el paciente (`resumen_paciente`). El responsable y el correo salen de `config.json`. Si cambias el texto, "
        "cambia `VERSION_AVISO` y a los cuidadores se les volverá a pedir que lo acepten.",
    ])

    H += h2("3.8 reporte.py: el reporte semanal para el médico")
    H += p("`resumen_semanal` hace las cuentas de los últimos 7 días (pastillas y actividades que tocaban y cuáles "
           "se marcaron) y `reporte_pdf` arma el PDF con reportlab. Hoy solo cuenta lo que ya debió pasar:")
    H += codigo("memoria/reporte.py", "resumen_semanal")
    H += nota("ojo", "Lo marcado no es lo tomado",
              "El reporte muestra lo que alguien marcó en la app; no comprueba que la persona se haya tomado la "
              "pastilla. Por eso el PDF lo dice al final.")
    return H


def capitulo_4() -> list:
    H = h1("4. La base de datos en Python (servidor/)")
    H += p("Las apps del paciente y del cuidador están en aparatos distintos, así que necesitan un lugar en común "
           "donde guardar y leer los datos: el **servidor de Memoria**. Es un programa en Python que corre en "
           "internet (por ejemplo, en PythonAnywhere) y guarda todo en un archivo **SQLite**.")
    H += figura(diagrama_servidor(), "Lo que pasa cuando el paciente toca «Ya lo hice»: la petición viaja con el "
                                     "token de su cuenta, el servidor revisa las reglas y guarda.")
    H += tabla(["Archivo", "Qué hace"], [
        ["`servidor/base_datos.py`", "Las tablas de SQLite y cómo leer, guardar y borrar documentos."],
        ["`servidor/cuentas.py`", "Crear cuenta, entrar, cuenta anónima, sesiones y recuperar la contraseña."],
        ["`servidor/reglas.py`", "Quién puede leer, crear, cambiar o borrar cada dato."],
        ["`servidor/datos.py`", "Las operaciones con los datos, siempre después de revisar las reglas."],
        ["`servidor/app.py`", "Las direcciones web (con Flask) que usan las apps."],
        ["`servidor/correo.py`", "Mandar el código de recuperación con Gmail."],
        ["`servidor/configuracion.py`", "Lee `config_servidor.json` (la base de datos y la cuenta de Gmail)."],
        ["`servidor/wsgi.py`", "La entrada que usa PythonAnywhere para encender el servidor."],
        ["`memoria/servidor_remoto.py`", "El otro lado: cómo las apps le hablan al servidor."],
    ], [150, 330])

    H += h2("4.1 base_datos.py: documentos en SQLite")
    H += p("Los datos se guardan como **documentos**, cada uno con una ruta, igual que en las carpetas de tu "
           "computadora: `pacientes/abc` es un paciente y `pacientes/abc/familiares/xyz` un familiar suyo. La tabla "
           "`documentos` tiene tres columnas: la ruta, la colección (la ruta sin el último pedazo, para encontrar "
           "rápido todos los de una colección) y los datos en texto JSON.")
    H += figura(diagrama_datos(), "Así están organizados los datos. `{pid}`, `{uid}` e `{id}` son identificadores.")
    H += p("Cada petición se hace dentro de una **transacción**: o se guarda todo, o nada. Así dos apps que guardan "
           "al mismo tiempo no se pisan:")
    H += codigo("servidor/base_datos.py", "BaseDeDatos.transaccion")
    H += p("Además de `documentos` hay tablas para las **cuentas**, las **sesiones** abiertas, los **códigos** de "
           "recuperación y los **intentos fallidos** de contraseña.")

    H += h2("4.2 cuentas.py: contraseñas cifradas y tokens")
    H += p("La contraseña **nunca se guarda**. Se guarda una *huella* calculada con PBKDF2: sirve para comprobar si "
           "una contraseña es correcta, pero no para saber cuál era.")
    H += codigo("servidor/cuentas.py", desde="def cifrar_contrasena", hasta="return hmac.compare_digest(calculada.hex(), huella)")
    H += vinetas([
        "La **sal** son 16 bytes al azar distintos para cada cuenta: dos personas con la misma contraseña tienen "
        "huellas diferentes.",
        "Calcular la huella 200,000 veces hace muy lento adivinar contraseñas probando millones.",
        "Al entrar, la app recibe un **token**: un texto largo al azar que manda en cada petición para demostrar "
        "quién es. En la base solo se guarda su huella, así que un archivo robado no sirve para entrar.",
        "Si alguien falla la contraseña 5 veces en 10 minutos, tiene que esperar (contra quien intente adivinarla).",
        "**Recuperar la contraseña:** `pedir_codigo` crea un código de 6 números que vence en 30 minutos, y "
        "`restablecer` lo comprueba (máximo 5 intentos), cambia la contraseña y cierra las demás sesiones.",
    ])

    H += h2("4.3 reglas.py: quién puede hacer qué")
    H += p("Es el archivo más importante para la seguridad. Antes de cada lectura o cambio, el servidor pregunta a "
           "las reglas. Por ejemplo, para quitar a alguien del equipo:")
    H += codigo("servidor/reglas.py", "quita_cuidador")
    H += p("Fíjate en la última línea: aunque alguien modifique la app, el servidor no deja al paciente sin "
           "familiares. La tabla completa de reglas está en la sección 8.7.")
    H += nota("idea", "La app pregunta, el servidor decide",
              "La app esconde los botones que tu rol no permite (por ejemplo, editar si eres vecino) y avisa con un "
              "mensaje amable. Pero quien decide es el servidor: las reglas viven ahí, donde nadie las puede cambiar "
              "desde su celular.")

    H += h2("4.4 datos.py y app.py: las operaciones y las direcciones web")
    H += p("Las apps solo necesitan 7 operaciones, las mismas que tiene el modo demostración:")
    H += tabla(["Operación", "Dirección", "Qué hace"], [
        ["`leer`", "`/api/datos/leer`", "Un documento por su ruta."],
        ["`consultar`", "`/api/datos/consultar`", "Una colección, con filtros (`desde`, `contiene`), orden y límite. "
                                                  "Solo devuelve lo que esa cuenta puede ver."],
        ["`guardar`", "`/api/datos/guardar`", "Escribe un documento; con `combinar` solo cambia los campos dados."],
        ["`agregar`", "`/api/datos/agregar`", "Crea un documento con ID al azar y lo devuelve."],
        ["`borrar`", "`/api/datos/borrar`", "Borra un documento."],
        ["`agregar-a-lista`", "`/api/datos/agregar-a-lista`", "Agrega a una lista sin repetir (unirse al equipo)."],
        ["`quitar-de-lista`", "`/api/datos/quitar-de-lista`", "Quita de una lista (salir o quitar del equipo)."],
    ], [90, 150, 240])
    H += p("En `app.py`, una sola función atiende las 7: busca la operación, revisa el token y la corre dentro de "
           "una transacción:")
    H += codigo("servidor/app.py", "crear_app.datos")
    H += p("Las cuentas tienen sus propias direcciones (`/api/cuentas/crear`, `entrar`, `anonima`, `salir`, "
           "`recuperar` y `restablecer`). Cualquier error se contesta en JSON con un mensaje en español, por ejemplo "
           "`{\"error\": \"No tienes permiso para ver o cambiar estos datos.\"}`.")

    H += h2("4.5 servidor_remoto.py: el lado de las apps")
    H += p("Tiene dos clases con los mismos métodos que antes tenía Firebase: `Cuenta` (crear, entrar, anónima, "
           "recuperar y salir) y `BaseDeDatos` (las 7 operaciones). Todas pasan por esta función:")
    H += codigo("memoria/servidor_remoto.py", "_pedir")
    H += p("Si no hay internet, el mensaje es *Sin conexión con el servidor de Memoria*; si el servidor contesta un "
           "error, se muestra el mensaje que mandó. La sesión guardada incluye la dirección del servidor: si cambia, "
           "se pide entrar otra vez.")
    H += nota("idea", "Dos clases intercambiables",
              "`BaseDeDatos` (servidor) y `AlmacenDemo` (archivo local) tienen los mismos métodos, así que `Memoria` "
              "usa `self.db` sin saber cuál es. En Python a esto se le llama *duck typing*: si camina como pato y "
              "hace cuac como pato, es un pato.")

    H += h2("4.6 correo.py: el código por Gmail")
    H += p("Gmail no deja usar la contraseña normal de la cuenta: pide una *contraseña de aplicación* de 16 letras. "
           "Se manda por el puerto 587 con cifrado TLS, el que PythonAnywhere permite en las cuentas gratuitas. Si "
           "el correo no está configurado, el código se escribe en la consola del servidor, lo que sirve para "
           "probar en tu computadora.")

    H += h2("4.7 almacen_demo.py y semilla_demo.py: el modo demostración")
    H += p("`AlmacenDemo` guarda todo en un archivo JSON con las mismas rutas. Lee el archivo en cada operación (así "
           "ve lo que guardó la otra app) y escribe primero un archivo temporal que luego reemplaza al real, para "
           "que nunca quede a medias. La primera vez, `sembrar_demo()` crea a **María** (centro de León), su familia, "
           "sus medicinas, su agenda, su zona segura, su domicilio y un equipo con un médico y un vecino.")
    return H


def capitulo_5() -> list:
    H = h1("5. La clase Memoria (memoria/api.py)")
    H += p("Es la puerta de entrada al núcleo: todo lo que las apps hacen con los datos pasa por aquí. Cada app "
           "crea **un solo objeto** al arrancar:")
    H += codigo("memoria/api.py", "Memoria.__init__")
    H += p("En modo demostración `self.db` es un `AlmacenDemo`. Con servidor se crea la `Cuenta` (recuperando la "
           "que estaba guardada) y la `BaseDeDatos` que la usa. Si la sesión guardada era de otro servidor (o de "
           "cuando se usaba Firebase), se borra y se empieza de cero.")

    H += h2("5.1 Todos los métodos")
    H += tabla(["Tema", "Métodos", "Qué hacen"], [
        ["Cuentas y privacidad", "`registrar_cuidador`, `iniciar_sesion`, `recuperar_contrasena`, "
                                 "`restablecer_contrasena`, `cerrar_sesion`, `perfil`, `aviso_pendiente`, "
                                 "`aceptar_aviso`, `asegurar_sesion_dispositivo`",
         "Crear la cuenta (aceptando el aviso), entrar, salir, recuperar la contraseña con el código del correo y la "
         "cuenta anónima del aparato del paciente."],
        ["Pacientes", "`paciente_id`, `mis_pacientes`, `paciente_actual`, `elegir_paciente`, `leer_paciente`, "
                      "`crear_paciente`, `actualizar_paciente`",
         "Saber con qué paciente se trabaja, leerlo, crearlo (con el consentimiento) y cambiar sus datos."],
        ["Equipo", "`rol_en`, `puede_editar`, `es_familiar`, `equipo`, `crear_codigo`, `unirse_como_cuidador`, "
                   "`quitar_del_equipo`, `dejar_de_cuidar`",
         "Invitar con un rol, unirse con el código, quitar a alguien y salirse."],
        ["Aparato del paciente", "`vincular_dispositivo`, `desvincular_dispositivo`, `desvincular_celular`",
         "Conectar y desconectar el celular o la PC del paciente."],
        ["Ubicación", "`reportar_ubicacion`, `recorrido_de_hoy`, `guardar_zona_segura`, `guardar_domicilio`",
         "Guardar la posición (y avisar por zona o batería), la zona segura y el domicilio."],
        ["Pastillas y agenda", "`medicamentos`, `tomas_de_hoy`, `registrar_toma`, `desmarcar_toma`, `agenda`, "
                               "`hechos_de_hoy`, `marcar_hecho`, `desmarcar_hecho`",
         "Leer, marcar y desmarcar."],
        ["Alertas", "`pedir_ayuda`, `alertas`, `alertas_nuevas`, `marcar_alerta_atendida`",
         "El botón de ayuda y las alertas."],
        ["Familia, bitácora y reporte", "`familiares`, `familiar`, `guardar_familiar`, `guardar_medicamento`, "
                                        "`guardar_evento`, `borrar`, `bitacora`, `agregar_nota`, `semana`",
         "Leer, crear, cambiar y borrar, y los datos del reporte semanal."],
    ], [80, 220, 180])

    H += h2("5.2 Códigos para vincular e invitar")
    H += codigo("memoria/api.py", "Memoria.crear_codigo")
    H += p("Los códigos usan letras y números **sin 0, O, 1 ni I**, porque se confunden al dictarlos. Si por "
           "casualidad el código ya existía, el servidor rechaza la escritura y se prueba otro, hasta 3 veces.")

    H += h2("5.3 Quitar a alguien del equipo o salirse")
    H += codigo("memoria/api.py", "Memoria.quitar_del_equipo")
    H += p("La app revisa primero lo mismo que revisará el servidor, para dar un mensaje claro (por ejemplo, *Invita "
           "a otro familiar antes de salir*). Luego quita el UID de la lista `cuidadores` y su rol en una sola "
           "operación, y borra su ficha del equipo. Puede volver con un código de invitación.")

    H += h2("5.4 Ubicación, zona segura y batería")
    H += codigo("memoria/api.py", "Memoria.reportar_ubicacion")
    H += vinetas([
        "Se guardan `ubicacion` y `bateria` en el paciente: es lo que el cuidador ve en el mapa.",
        "**Zona segura:** solo se crea la alerta cuando *sale* (de dentro a fuera); `fueraDeZona` recuerda que ya "
        "estaba fuera para no repetirla cada 2 minutos.",
        "**Batería:** con 15% se crea la alerta `bateria` y con 5% la alerta `bateria_critica`, las dos con la "
        "ubicación de ese momento. `avisoBateria` recuerda cuál se mandó.",
        "Al **recorrido** solo se agrega un punto si se movió más de 25 metros o pasaron 10 minutos.",
    ])

    H += h2("5.5 Marcar y desmarcar")
    H += codigo("memoria/api.py", desde="def registrar_toma", hasta="self.db.borrar(f\"{rutas_de(pid)['hechos']}")
    H += p("Marcar escribe el documento con el ID predecible y anota quién lo marcó (`paciente` o el nombre del "
           "cuidador); desmarcar lo borra. Las reglas del servidor solo dejan borrar a familiares y médicos: el "
           "aparato del paciente puede marcar, pero no desmarcar.")

    H += h2("5.6 El botón de ayuda y la semana")
    H += codigo("memoria/api.py", "Memoria.pedir_ayuda")
    H += p("La alerta se guarda con la ubicación; las apps del equipo la ven en su siguiente revisión (cada 10 "
           "segundos). `semana(pid)` junta los datos de los últimos 7 días para el reporte del médico.")
    return H


def capitulo_6() -> list:
    H = h1("6. Apps de computadora (escritorio/)")
    H += h2("6.1 tkinter en una página")
    H += tabla(["Pieza", "Qué es"], [
        ["`tk.Tk`", "La ventana principal. Las dos apps heredan de ella."],
        ["`tk.Frame`", "Un contenedor (una caja) para agrupar otros elementos."],
        ["`tk.Label`, `tk.Button`, `tk.Entry`, `tk.Canvas`", "Texto, botón, caja de texto y lienzo para dibujar."],
        ["`ttk.Notebook`, `ttk.Treeview`", "Pestañas y tablas (las usa el cuidador)."],
        ["`pack` / `grid` / `place`", "Tres formas de acomodar elementos: uno tras otro, en cuadrícula o en una "
                                      "posición exacta."],
        ["`bind(\"<ButtonPress-1>\", funcion)`", "Llama a la función cuando pasa algo; aquí, al presionar el "
                                                "botón izquierdo del mouse."],
        ["`after(ms, funcion)`", "Llama a la función dentro de esos milisegundos: el temporizador de tkinter."],
        ["`tk.StringVar`", "Una variable conectada a una caja de texto: si cambia una, cambia la otra."],
        ["`mainloop()`", "Deja la ventana abierta, respondiendo a clics y teclas."],
    ], [190, 290])
    H += nota("ojo", "Solo el hilo principal toca la ventana",
              "tkinter no permite cambiar la ventana desde otro hilo. Por eso las peticiones van en otro hilo y su "
              "resultado se le entrega al hilo principal con la clase `Tareas`. También los valores de las cajas de "
              "texto se leen **antes** de lanzar la petición y se pasan ya leídos.")

    H += h2("6.2 utilidades.py: piezas compartidas")
    H += h3("Tareas: pedir datos sin congelar la ventana")
    H += figura(diagrama_tareas(), "El trabajo lento ocurre en otro hilo; el dibujo, siempre en el principal.")
    H += codigo("escritorio/utilidades.py", "Tareas")
    H += h3("Otras piezas")
    H += tabla(["Pieza", "Qué hace"], [
        ["`Voz`", "Lee textos en voz alta (pyttsx3) en su propio hilo; si una frase falla, sigue con las siguientes."],
        ["`llamar(telefono)` / `abrir_url(url)`", "Abre la app de llamadas o el navegador (Google Maps, WhatsApp)."],
        ["`imagen_redonda(foto, nombre, lado)`", "La foto recortada o, si no hay, las iniciales sobre un color."],
        ["`dibujar_qr(lienzo, contenido, lado)`", "Dibuja el QR en un Canvas."],
        ["`tarjeta_qr_para_imprimir(familiar)`", "Imagen con foto, nombre y QR del familiar."],
        ["`tarjeta_identificacion_para_imprimir(paciente)`", "Tarjeta «Si me encuentras, ayúdame» con su QR."],
        ["`mostrar_aviso_privacidad(ventana, al_aceptar)`", "Ventana con el aviso, con los botones Acepto / No "
                                                           "acepto si hace falta aceptarlo."],
    ], [190, 290])

    H += h2("6.3 App del paciente (escritorio/paciente.py)")
    H += p("Letra muy grande, botones enormes, un color para cada sección y casi todo se puede **escuchar**. Cada "
           "pantalla es un método `pantalla_...`; `mostrar` borra lo que había y guarda la anterior en un historial, "
           "y `volver` regresa:")
    H += codigo("escritorio/paciente.py", desde="def mostrar(self, pantalla", hasta="self.mostrar(self.pantalla_inicio, guardar=False)")
    H += tabla(["Pantalla", "Qué muestra", "Qué usa del núcleo"], [
        ["`pantalla_vincular`", "Caja para el código de 6 letras y el aviso de privacidad.", "`vincular_dispositivo`"],
        ["`pantalla_inicio`", "Saludo, fecha, hora, 4 botones grandes, «¿Dónde estoy?» y el botón de ayuda.",
         "`medicamentos`, `tomas_de_hoy`"],
        ["`pantalla_familia` / `pantalla_ficha`", "Fotos de la familia y la ficha de cada quien, en voz alta.",
         "`familiares`"],
        ["`pantalla_pastillas`", "Dosis de hoy con la foto de cada pastilla y «Ya me la tomé».", "`registrar_toma`"],
        ["`pantalla_mi_dia`", "La agenda de hoy con «Ya lo hice».", "`agenda`, `hechos_de_hoy`, `marcar_hecho`"],
        ["`pantalla_donde`", "La dirección y la foto de su casa, y a quién llamar.", "`leer_paciente`"],
        ["`pantalla_ayuda`", "Avisa a la familia; botones para llamar, mandar WhatsApp o llamar al 911.",
         "`pedir_ayuda`"],
        ["`pantalla_ajustes` / `pantalla_privacidad`", "Probar la voz, el aviso de privacidad y desvincular.",
         "`desvincular_dispositivo`"],
    ], [130, 220, 130])
    H += h3("Marcar actividades en «Mi día»")
    H += codigo("escritorio/paciente.py", "AppPaciente.pantalla_mi_dia")
    H += p("El botón aparece solo cuando ya es hora (`ahora`) o ya pasó (`paso`). No hay botón para desmarcar: eso "
           "lo hace la familia desde su app.")
    H += h3("El botón de emergencia")
    H += codigo("escritorio/paciente.py", "AppPaciente.boton_sos")
    H += p("Un `Canvas` rojo que se llena mientras se mantiene presionado. Solo con **2.5 segundos** se abre la "
           "pantalla de ayuda, así un toque accidental no asusta a nadie.")
    H += h3("Recordatorios")
    H += p("Cada 30 segundos, `revisar_recordatorios` lee las tomas y las actividades hechas (las medicinas y la "
           "agenda se guardan 5 minutos en memoria). Si toca algo, `aviso_grande` abre una ventana encima de todas, "
           "con sonido, voz, la foto de la pastilla y el botón para marcarlo.")

    H += h2("6.4 App del cuidador (escritorio/cuidador.py)")
    H += h3("Al abrir: ¿qué pantalla toca?")
    H += figura(diagrama_arranque(), "Lo decide `arrancar()` después de leer el perfil y la lista de pacientes.")
    H += p("En el login, *Crear cuenta* pide aceptar el aviso de privacidad, y *¿Olvidaste tu contraseña?* manda el "
           "código y abre `ventana_restablecer` para escribirlo junto con la contraseña nueva.")
    H += h3("La pantalla principal: 7 pestañas")
    H += tabla(["Pestaña", "Qué tiene"], [
        ["Inicio", "Foto, última ubicación, batería, medicinas y agenda de hoy con su estado."],
        ["Ubicación", "Mapa con el recorrido y la zona segura. Al lado: radio de la zona, «Marcar su casa en el mapa», "
                      "«Su casa es donde está ahora» y el domicilio con foto."],
        ["Agenda", "Tabla **Hoy** con «Marcar como hecha» y «Desmarcar», y el formulario de actividades."],
        ["Medicinas", "Dosis de hoy con «Marcar como tomada» y «Desmarcar», y el formulario con foto de la pastilla."],
        ["Familia", "Familiares con foto, su QR y la tarjeta para imprimir."],
        ["Equipo y ajustes", "Datos del paciente, tarjeta de identificación, celular (código y desvincular), invitar "
                             "con un rol, quitar del equipo, dejar de cuidar y el aviso de privacidad."],
        ["Bitácora", "Notas del equipo y el **reporte semanal para el médico (PDF)**."],
    ], [90, 390])
    H += h3("Dos ritmos para leer datos")
    H += codigo("escritorio/cuidador.py", "AppCuidador.ciclo")
    H += p("Cada 10 segundos `ciclo` lee solo lo pequeño (el paciente, las alertas nuevas, los puntos nuevos y lo "
           "marcado hoy); cada 30 vueltas (5 minutos) y después de cada cambio, `recargar_todo` lee todo. Así lo que "
           "marque el paciente se ve en pocos segundos.")
    H += h3("Alertas")
    H += p("`mostrar_alertas` dibuja una franja roja por cada alerta sin atender, con su texto según el tipo "
           "(`texto_alerta`): pidió ayuda, salió de su zona segura o tiene poca batería. Si la alerta es nueva, "
           "`aviso_emergencia` abre una ventana encima de todo, con timbres y voz. Si su celular lleva más de 30 "
           "minutos sin ubicación, aparece una franja naranja y una ventana, una sola vez.")
    H += h3("La zona segura en el mapa")
    H += codigo("escritorio/cuidador.py", "AppCuidador.dibujar_zona")
    H += p("`tkintermapview` no dibuja círculos, así que la zona se dibuja como un polígono con los puntos de "
           "`puntos_de_circulo`. Para marcar la casa, el mapa avisa con `add_left_click_map_command` en qué "
           "coordenadas hiciste clic.")
    H += h3("Quitar del equipo")
    H += codigo("escritorio/cuidador.py", "AppCuidador.quitar_miembro")
    return H


def capitulo_7() -> list:
    H = h1("7. Apps de celular (movil/)")
    H += h2("7.1 Flet en una página")
    H += tabla(["", "tkinter (computadora)", "Flet (celular)"], [
        ["Una pantalla es…", "un método que dibuja en un Frame", "una función que devuelve un `ft.View`"],
        ["Cambiar de pantalla", "`self.mostrar(self.pantalla_x)`", "`page.navigate(\"/x\")`"],
        ["Pedir datos sin congelar", "`Tareas` (hilo y cola)", "`async` / `await` con `en_hilo`"],
        ["Repetir cada cierto tiempo", "`after(30000, funcion)`",
         "bucle con `await asyncio.sleep(30)` lanzado con `page.run_task`"],
        ["Preguntar «¿seguro?»", "`messagebox.askyesno`", "`ft.AlertDialog` con `page.show_dialog`"],
        ["Estructura", "una clase con métodos", "todo dentro de `async def main(page)`, con funciones internas"],
    ], [110, 170, 200])
    H += codigo("movil/comun.py", desde="for carpeta in", hasta="return await asyncio.to_thread")
    H += p("`comun.py` agrega la carpeta del núcleo a `sys.path` (dentro de la APK, `construir.py` la copia junto a "
           "la app) y define `en_hilo`, `avatar` y `aviso` (mensaje breve abajo de la pantalla).")

    H += h2("7.2 App del paciente (movil/paciente/main.py)")
    H += codigo("movil/paciente/main.py", desde="async def main(page", hasta="estado: dict = {")
    H += tabla(["Ruta", "Pantalla"], [
        ["`/vincular`", "Escribir el código (la primera vez) y leer el aviso de privacidad."],
        ["`/`", "Inicio: saludo, fecha, hora, botones grandes, «¿Dónde estoy?» y el botón de ayuda."],
        ["`/familia`, `/familia/<id>`", "Mi familia y la ficha de cada quien."],
        ["`/pastillas`", "Mis pastillas, con la foto de cada una."],
        ["`/dia`", "Mi día, con «Ya lo hice»."],
        ["`/donde`", "¿Dónde estoy? (qué tan lejos está de su casa y cómo llegar)."],
        ["`/ayuda`", "Avisa a la familia, abre la llamada y ofrece mandar su ubicación por WhatsApp."],
        ["`/ajustes`, `/privacidad`", "Ajustes y el aviso de privacidad."],
    ], [130, 350])
    H += figura(diagrama_rutas(), "Para la ruta `/familia/ana` se apilan tres pantallas: el botón Atrás funciona solo.")
    H += h3("Ubicación y batería")
    H += codigo("movil/paciente/main.py", "main.rastrear")
    H += p("Cada 30 segundos lee la batería. La ubicación se manda cada 2 minutos **o en cuanto la batería baja a 15% "
           "o a 5%**, y en ese caso también aparece un aviso grande: *Carga tu celular*. `nivel_avisado` evita "
           "mandarla otra vez por el mismo nivel, y se reinicia cuando el celular se carga.")
    H += h3("El botón de ayuda")
    H += codigo("movil/paciente/main.py", "main.vista_ayuda.enviar_alerta")
    H += p("Vibra, intenta leer la posición actual, manda la alerta y, si tiene contacto principal, **abre la llamada** "
           "(solo falta tocar el botón verde del teléfono).")
    H += h3("¿Dónde estoy?")
    H += codigo("movil/paciente/main.py", "main.vista_donde")

    H += h2("7.3 App del cuidador (movil/cuidador/main.py)")
    H += p("Misma estructura, con una barra de navegación de 6 pestañas (Inicio, Ubicación, Agenda, Medicinas, Familia "
           "y Más). Las rutas nuevas son `/zona` (zona segura y domicilio, tocando el mapa), `/identificacion` (QR "
           "para la cartera), `/privacidad`, `/aviso` (aceptar el aviso) y `/restablecer` (código del correo).")
    H += h3("Preguntar antes de quitar o desmarcar")
    H += codigo("movil/cuidador/main.py", "main.confirmar")
    H += nota("ojo", "Esperar a que la ventana se cierre",
              "En las pruebas, si el aviso verde de abajo aparecía justo cuando la ventana de confirmación se estaba "
              "cerrando, la ventana se quedaba dibujada. Por eso hay un `await asyncio.sleep(0.4)` antes de seguir.")
    H += h3("La zona segura tocando el mapa")
    H += codigo("movil/cuidador/main.py", "main.vista_zona.al_tocar_mapa")
    H += p("`flet_map` avisa en qué coordenadas tocaste (`e.coordinates`); el círculo se dibuja con un `CircleLayer` "
           "en metros reales (`use_radius_in_meter=True`).")
    H += h3("Vigilar alertas cada 10 segundos")
    H += codigo("movil/cuidador/main.py", "main.vigilar")
    H += p("Lee a la vez el paciente, las alertas nuevas y lo marcado hoy. Inicio y mapa se redibujan siempre; agenda y "
           "medicinas solo si cambió algo, para que la lista no se mueva mientras la lees.")

    H += h2("7.4 Convertir las apps en APK")
    H += codigo("movil/construir.py", "main")
    H += p("Copia `memoria/`, `config.json` y `comun.py` dentro de la carpeta de la app, corre `flet build apk` y al "
           "terminar borra las copias. La APK lleva dentro la **dirección del servidor** de `config.json`: si la "
           "cambias, hay que volver a compilar.")
    return H


def capitulo_8() -> list:
    H = h1("8. Flujos completos")
    H += h2("8.1 Primer uso")
    H += vinetas([
        "El cuidador crea su cuenta aceptando el aviso de privacidad (`registrar_cuidador`).",
        "Registra a la persona que cuida, confirmando su consentimiento (`crear_paciente`): queda como su primer "
        "cuidador, con rol familiar.",
        "Agrega familia, medicinas (con foto), agenda, zona segura y domicilio.",
        "Vincula el aparato del paciente (siguiente sección) e imprime su tarjeta de identificación.",
    ], numeradas=True)
    H += h2("8.2 Vincular el aparato del paciente")
    H += figura(diagrama_vincular(), "De ahí en adelante el aparato del paciente nunca escribe correo ni contraseña.")
    H += h2("8.3 Invitar, quitar y salir del equipo")
    H += vinetas([
        "Un familiar o médico genera un código de invitación con un rol: `crear_codigo(pid, nombre, \"cuidador\", rol)`.",
        "La persona invitada crea su cuenta y escribe el código: `unirse_como_cuidador(codigo)`.",
        "Un familiar puede quitarla después (`quitar_del_equipo`), y cualquiera puede salirse (`dejar_de_cuidar`), "
        "siempre que quede al menos un familiar.",
    ], numeradas=True)
    H += h2("8.4 Emergencia")
    H += figura(diagrama_emergencia(), "La alerta llega a las apps del equipo en su siguiente revisión, como máximo "
                                       "10 segundos después.")
    H += h2("8.5 Batería baja y zona segura")
    H += figura(diagrama_bateria(), "Con 5% pasa lo mismo, con la alerta «bateria_critica». Al salir de la zona segura, "
                                    "la alerta es «zona».")
    H += h2("8.6 Pastillas y actividades")
    H += vinetas([
        "El cuidador agrega un medicamento con sus horarios y su foto, o una actividad de la agenda.",
        "A la hora indicada, la app del paciente avisa en grande (con voz en la computadora y vibración en el celular).",
        "La persona toca *Ya me la tomé* o *Ya lo hice*.",
        "El cuidador lo ve marcado (con quién y a qué hora) en pocos segundos. Si fue un error, un familiar o médico lo "
        "desmarca y vuelve a quedar pendiente.",
        "Cada semana, el reporte en PDF resume todo para el médico.",
    ], numeradas=True)
    H += h2("8.7 Seguridad: las reglas del servidor")
    H += tabla(["Colección", "Quién puede leer", "Quién puede escribir o borrar"], [
        ["`cuidadores/{uid}`", "Solo esa cuenta", "Solo esa cuenta"],
        ["`vinculos/{codigo}`", "Quien conozca el código (no se pueden listar)", "Crear: un familiar o médico"],
        ["`pacientes/{pid}`", "Sus cuidadores y su aparato",
         "Crear: una cuenta con correo, como único cuidador. Cambiar: familiares y médicos (datos, zona, domicilio, "
         "desvincular); el aparato (ubicación y batería); unirse o vincular con código vigente; quitar del equipo "
         "dejando al menos un familiar"],
        ["`familiares`, `medicamentos`, `agenda`", "Cuidadores y aparato", "Familiares y médicos"],
        ["`tomas`, `hechos`", "Cuidadores y aparato", "Marcar: cuidadores y aparato. Desmarcar: familiares y médicos"],
        ["`alertas`", "Cuidadores", "Crear: el aparato. Cambiar: cuidadores, solo `atendida` y `atendidaPor`"],
        ["`recorrido`", "Cuidadores", "Crear: el aparato"],
        ["`equipo/{uid}`", "Cuidadores y aparato", "Cada quien el suyo; un familiar puede borrar el de otro"],
        ["`bitacora`", "Cuidadores", "Crear: cuidadores, firmando con su propio UID"],
    ], [120, 150, 210])
    H += p("Además, las consultas solo devuelven los documentos que esa cuenta puede ver, y `pruebas/prueba_servidor.py` "
           "comprueba estas reglas con cuentas de prueba.")
    return H


def capitulo_9() -> list:
    H = h1("9. Ejecutar, probar y publicar")
    H += h2("9.1 Preparar la computadora (una sola vez)")
    H += ejemplo('''
python -m venv .venv
.venv\\Scripts\\python.exe -m pip install -r requirements.txt
''', "txt")
    H += h2("9.2 Comandos")
    H += tabla(["Para…", "Comando (desde la carpeta memoria-python)"], [
        ["Encender el servidor en tu computadora", "`.venv\\Scripts\\python.exe -m servidor`"],
        ["Abrir el paciente en la computadora", "`.venv\\Scripts\\python.exe -m escritorio.paciente`"],
        ["Abrir el cuidador en la computadora", "`.venv\\Scripts\\python.exe -m escritorio.cuidador`"],
        ["Probar la app de celular en una ventana", "`.venv\\Scripts\\flet.exe run movil\\paciente\\main.py`"],
        ["Probar el núcleo (modo demostración)", "`.venv\\Scripts\\python.exe -m pruebas.prueba_nucleo`"],
        ["Probar el servidor y sus reglas", "`.venv\\Scripts\\python.exe -m pruebas.prueba_servidor`"],
        ["Compilar la APK", "`.venv\\Scripts\\python.exe movil\\construir.py paciente apk`"],
        ["Volver a generar este PDF", "`.venv\\Scripts\\python.exe docs\\generar_pdf.py`"],
    ], [170, 310])
    H += p("Para forzar el modo demostración, escribe antes en PowerShell `$env:MEMORIA_DEMO = \"1\"`.")
    H += h2("9.3 Publicar el servidor")
    H += p("Para que los celulares lo alcancen desde cualquier red, el servidor tiene que estar en internet. La guía "
           "paso a paso está en `docs/PUBLICAR-SERVIDOR.md`: crear la contraseña de aplicación de Gmail, subir la "
           "carpeta `servidor` a PythonAnywhere (gratis), configurar el archivo WSGI, cambiar la dirección en "
           "`config.json` y volver a compilar las APK.")
    H += h2("9.4 Dónde quedan los archivos")
    H += tabla(["Archivo", "Dónde", "Qué guarda"], [
        ["`config.json`", "Raíz del proyecto", "Dirección del servidor y responsable del aviso de privacidad."],
        ["`servidor/config_servidor.json`", "Carpeta del servidor", "Cuenta y contraseña de aplicación de Gmail."],
        ["`servidor/memoria.db`", "Carpeta del servidor", "La base de datos: haz respaldos de vez en cuando."],
        ["`sesion_paciente.json`, `sesion_cuidador.json`", "Carpeta `.memoria` de tu usuario (en el celular, la "
                                                          "carpeta privada de la app)", "La sesión de cada app."],
        ["`demo.json`", "La misma carpeta", "La base de datos del modo demostración."],
    ], [150, 170, 160])
    return H


def capitulo_10() -> list:
    H = h1("10. Límites y siguientes pasos")
    H += h2("10.1 Lo que todavía no hace")
    H += vinetas([
        "**Ubicación con la app cerrada:** el celular del paciente solo manda su posición mientras la app está abierta.",
        "**Avisos con la app del cuidador cerrada:** las alertas se ven al revisar cada 10 segundos; no hay avisos "
        "push. Para no depender de eso, el botón de ayuda también abre la llamada.",
        "**Escanear QR:** las apps generan e imprimen los QR, pero no los escanean con la cámara.",
        "**Voz y reporte en el celular:** la voz y el reporte en PDF existen solo en la computadora.",
    ])
    H += h2("10.2 Lo que falta probar")
    H += vinetas([
        "El servidor publicado en internet, con Gmail mandando correos de verdad.",
        "Las APK en celulares reales, ya con la dirección del servidor publicado.",
        "Usarla con personas reales: un adulto mayor, un cuidador y, si se puede, un médico.",
    ])
    H += h2("10.3 Ejercicios para aprender")
    H += vinetas([
        "**Fácil:** cambia los colores de la app del paciente (diccionario `C` al inicio de cada archivo).",
        "**Fácil:** cambia `BATERIA_BAJA` a 20% en `config.py` y corre la prueba del núcleo.",
        "**Medio:** agrega a `prueba_servidor.py` una prueba de que un vecino no puede desmarcar una toma.",
        "**Medio:** pide un PIN antes de abrir los ajustes del paciente.",
        "**Medio:** en el reporte semanal, agrega una tabla de las actividades día por día.",
        "**Reto:** escanear QR con la cámara web (`opencv-python` y `pyzbar`) y usar `qr.leer_qr()`.",
    ], numeradas=True)
    H += h2("10.4 Glosario")
    H += tabla(["Palabra", "Significado"], [
        ["Servidor", "Programa que está siempre encendido en internet y atiende las peticiones de las apps."],
        ["Flask", "Librería de Python para hacer servidores web."],
        ["SQLite", "Base de datos guardada en un solo archivo; viene incluida con Python (`sqlite3`)."],
        ["JSON", "Formato de texto para mandar datos, parecido a los diccionarios de Python."],
        ["API / REST", "Las direcciones que ofrece el servidor; se usan con peticiones web (aquí, siempre POST)."],
        ["Token", "Credencial temporal que demuestra quién eres sin mandar la contraseña en cada petición."],
        ["PBKDF2", "Forma de calcular la huella de una contraseña: lenta a propósito, para que adivinarla cueste."],
        ["Transacción", "Un grupo de cambios que se guarda completo o no se guarda."],
        ["WSGI", "La forma estándar en que un servidor (como PythonAnywhere) enciende una app web de Python."],
        ["Hilo (thread)", "Una línea de ejecución. Con dos hilos, el programa hace dos cosas a la vez."],
        ["Asíncrono", "Código que puede pausarse mientras espera (`await`) sin detener todo lo demás."],
        ["Polling", "Preguntar cada cierto tiempo si hay algo nuevo; es lo que hacen `ciclo` y `vigilar`."],
        ["Haversine", "Fórmula para medir distancias sobre la superficie de la Tierra."],
        ["APK", "El archivo que instala una app en Android."],
    ], [110, 370])
    return H


def apendice(archivos: list[str]) -> list:
    H = h1("Apéndice: el código completo")
    H += p("Todos los archivos del programa, en orden de lectura. Los números de la izquierda son los números de "
           "línea. Los colores siguen la costumbre de los editores: azul para las palabras de Python, verde para "
           "los textos, gris para los comentarios, verde azulado para los nombres de funciones y clases, y morado "
           "para `self`.")
    for ruta in archivos:
        texto = leer(ruta)
        lineas = texto.split("\n")
        if lineas and lineas[-1] == "":
            lineas.pop()
        H += h2(ruta)
        H += [Paragraph(md(descripcion(ruta)) + f'  <font color="#5B6770">({len(lineas)} líneas)</font>', E["p"])]
        if lineas:
            H += bloque_de_codigo(lineas, 1, lexer_para(ruta))
        H.append(Spacer(1, 6))
    return H


# ---------------------------------------------------------------------------
# Páginas y armado
# ---------------------------------------------------------------------------

class Documento(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        marca = getattr(flowable, "_marca", None)
        if marca:
            nivel, texto, clave = marca
            self.canv.bookmarkPage(clave)
            self.canv.addOutlineEntry(texto, clave, level=nivel, closed=True)
            self.notify("TOCEntry", (nivel, texto, self.page, clave))


def pie_de_pagina(canv, doc):
    canv.saveState()
    canv.setStrokeColor(LINEA)
    canv.setLineWidth(0.6)
    canv.line(54, 40, letter[0] - 54, 40)
    canv.setFont("Texto", 8)
    canv.setFillColor(SUAVE)
    canv.drawString(54, 28, "Memoria · Explicación del código (versión Python)")
    canv.drawRightString(letter[0] - 54, 28, f"Página {doc.page}")
    canv.restoreState()


def hacer_portada(archivos: list[str]):
    lineas_python = sum(numero_de_lineas(a) for a in archivos if a.endswith(".py"))
    hoy = datetime.now()
    fecha = f"{fechas.fecha_larga(hoy)} de {hoy.year}"

    def portada(canv, doc):
        ancho, alto = letter
        canv.saveState()
        canv.setFillColor(AZUL)
        canv.rect(0, alto - 340, ancho, 340, stroke=0, fill=1)
        canv.setFillColor(colors.white)
        canv.setFont("Texto-Negrita", 11)
        canv.drawString(54, alto - 92, "EXPLICACIÓN COMPLETA DEL CÓDIGO")
        canv.setFont("Texto-Negrita", 58)
        canv.drawString(50, alto - 168, "Memoria")
        canv.setFont("Texto", 20)
        canv.drawString(54, alto - 204, "Versión en Python")
        canv.setFont("Texto", 11.5)
        canv.drawString(54, alto - 262, "Dos apps para personas con Alzheimer y quienes las cuidan,")
        canv.drawString(54, alto - 279, "para computadora (tkinter) y celular (Flet), con su base de datos en Python.")

        mosaicos = [
            ("App del paciente", "escritorio/paciente.py", "#1F5FBF"),
            ("App del cuidador", "escritorio/cuidador.py", "#1F5FBF"),
            ("App del paciente · celular", "movil/paciente/main.py", "#6A3FA0"),
            ("App del cuidador · celular", "movil/cuidador/main.py", "#6A3FA0"),
        ]
        for i, (titulo, archivo, color) in enumerate(mosaicos):
            x = 54 + (i % 2) * 258
            y = alto - 440 - (i // 2) * 82
            canv.setFillColor(colors.HexColor("#F4F6F9"))
            canv.roundRect(x, y, 246, 68, 8, stroke=0, fill=1)
            canv.setFillColor(colors.HexColor(color))
            canv.roundRect(x, y, 6, 68, 3, stroke=0, fill=1)
            canv.setFillColor(TINTA)
            canv.setFont("Texto-Negrita", 12)
            canv.drawString(x + 20, y + 40, titulo)
            canv.setFont("Codigo", 9.5)
            canv.setFillColor(SUAVE)
            canv.drawString(x + 20, y + 22, archivo)
        canv.setFillColor(colors.HexColor("#FFF5DC"))
        canv.roundRect(54, alto - 590, 504, 44, 8, stroke=0, fill=1)
        canv.setFillColor(TINTA)
        canv.setFont("Texto-Negrita", 11.5)
        canv.drawCentredString(ancho / 2, alto - 573, "Núcleo: memoria/   ·   Base de datos: servidor/ (Flask + SQLite)")

        canv.setFont("Texto-Negrita", 13)
        canv.drawString(54, 120, f"{len(archivos)} archivos  ·  {lineas_python:,} líneas de Python")
        canv.setFont("Texto", 10)
        canv.setFillColor(SUAVE)
        canv.drawString(54, 100, f"Generado el {fecha[0].lower() + fecha[1:]} con docs/generar_pdf.py "
                                 "(también escrito en Python).")
        canv.restoreState()

    return portada


def main():
    registrar_fuentes()
    preparar_estilos()
    archivos = archivos_del_proyecto()

    indice = TableOfContents(dotsMinLevel=0)
    indice.levelStyles = [E["toc0"], E["toc1"]]

    historia = [Spacer(1, 1), PageBreak(), Paragraph("Contenido", E["h1"]),
                HRFlowable(width="100%", thickness=1.4, color=AZUL, spaceBefore=2, spaceAfter=10), indice]
    historia += antes_de_empezar()
    historia += capitulo_1(archivos)
    historia += capitulo_2()
    historia += capitulo_3()
    historia += capitulo_4()
    historia += capitulo_5()
    historia += capitulo_6()
    historia += capitulo_7()
    historia += capitulo_8()
    historia += capitulo_9()
    historia += capitulo_10()
    historia += apendice(archivos)
    historia = pegar_titulos(historia)

    doc = Documento(
        str(SALIDA), pagesize=letter, leftMargin=54, rightMargin=54, topMargin=54, bottomMargin=58,
        title="Memoria: explicación del código (versión Python)", author="Memoria",
        subject="Explicación de todo el código de las apps Memoria y Memoria Cuidador en Python",
    )
    doc.multiBuild(historia, onFirstPage=hacer_portada(archivos), onLaterPages=pie_de_pagina)
    print(f"Listo: {SALIDA}")


if __name__ == "__main__":
    main()
