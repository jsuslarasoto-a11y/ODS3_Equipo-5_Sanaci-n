"""Cuentas y sesiones: crear cuenta, entrar, cuenta anónima, salir y recuperar la contraseña.

- Las contraseñas no se guardan: se guarda una "huella" calculada con PBKDF2 (hashlib), que sirve
  para comprobarlas pero no para saber cuáles eran.
- Al entrar, la app recibe un "token": un texto largo al azar que manda en cada petición para
  demostrar quién es. En la base solo se guarda su huella.
"""

import hashlib
import hmac
import re
import secrets
import sqlite3
import time

from .errores import ErrorServidor

ITERACIONES = 200_000
CORREO_VALIDO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DIAS_DE_SESION = 365
MINUTOS_CODIGO = 30
MAXIMO_INTENTOS = 5


def cifrar_contrasena(contrasena: str) -> str:
    sal = secrets.token_bytes(16)
    huella = hashlib.pbkdf2_hmac("sha256", contrasena.encode(), sal, ITERACIONES)
    return f"pbkdf2${ITERACIONES}${sal.hex()}${huella.hex()}"


def contrasena_correcta(contrasena: str, guardada: str) -> bool:
    _, iteraciones, sal, huella = guardada.split("$")
    calculada = hashlib.pbkdf2_hmac("sha256", contrasena.encode(), bytes.fromhex(sal), int(iteraciones))
    return hmac.compare_digest(calculada.hex(), huella)


def huella(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()


def _normalizar(correo: str | None) -> str:
    return (correo or "").strip().lower()


def _validar_contrasena(contrasena: str | None):
    if len(contrasena or "") < 6:
        raise ErrorServidor("La contraseña debe tener al menos 6 caracteres.")


def nueva_sesion(con: sqlite3.Connection, uid: str) -> str:
    token = secrets.token_urlsafe(32)
    con.execute("INSERT INTO sesiones (huella, uid, creada) VALUES (?, ?, ?)", (huella(token), uid, time.time()))
    return token


def usuario_de_token(con: sqlite3.Connection, token: str | None) -> dict | None:
    """La cuenta dueña del token, o None si el token no existe o ya venció."""
    if not token:
        return None
    fila = con.execute(
        "SELECT c.uid, c.correo, c.anonima, s.creada FROM sesiones s JOIN cuentas c ON c.uid = s.uid "
        "WHERE s.huella = ?", (huella(token),),
    ).fetchone()
    if not fila or time.time() - fila["creada"] > DIAS_DE_SESION * 86_400:
        return None
    return {"uid": fila["uid"], "correo": fila["correo"], "anonima": bool(fila["anonima"])}


def _respuesta(con, uid: str, correo: str | None, anonima: bool) -> dict:
    return {"uid": uid, "correo": correo, "anonima": anonima, "token": nueva_sesion(con, uid)}


def crear_cuenta(con: sqlite3.Connection, correo: str, contrasena: str) -> dict:
    correo = _normalizar(correo)
    if not CORREO_VALIDO.match(correo):
        raise ErrorServidor("El correo no es válido.")
    _validar_contrasena(contrasena)
    if con.execute("SELECT 1 FROM cuentas WHERE correo = ?", (correo,)).fetchone():
        raise ErrorServidor("Ya existe una cuenta con ese correo.")
    uid = secrets.token_hex(14)
    con.execute(
        "INSERT INTO cuentas (uid, correo, clave, anonima, creada) VALUES (?, ?, ?, 0, ?)",
        (uid, correo, cifrar_contrasena(contrasena), time.time()),
    )
    return _respuesta(con, uid, correo, False)


def crear_anonima(con: sqlite3.Connection) -> dict:
    """Cuenta sin correo ni contraseña, para el celular o la PC del paciente."""
    uid = secrets.token_hex(14)
    con.execute("INSERT INTO cuentas (uid, correo, clave, anonima, creada) VALUES (?, NULL, NULL, 1, ?)",
                (uid, time.time()))
    return _respuesta(con, uid, None, True)


def entrar(con: sqlite3.Connection, correo: str, contrasena: str) -> dict:
    correo = _normalizar(correo)
    if not correo or not contrasena:
        raise ErrorServidor("Escribe tu correo y tu contraseña.")
    ahora = time.time()
    fallos = con.execute("SELECT cuantos, desde FROM intentos WHERE correo = ?", (correo,)).fetchone()
    if fallos and fallos["cuantos"] >= MAXIMO_INTENTOS and ahora - fallos["desde"] < 600:
        raise ErrorServidor("Demasiados intentos. Espera unos minutos.", 429)
    cuenta = con.execute("SELECT uid, clave FROM cuentas WHERE correo = ?", (correo,)).fetchone()
    if not cuenta or not contrasena_correcta(contrasena, cuenta["clave"]):
        # Se cuentan los fallos de los últimos 10 minutos para frenar a quien intente adivinar.
        if fallos and ahora - fallos["desde"] < 600:
            con.execute("UPDATE intentos SET cuantos = cuantos + 1 WHERE correo = ?", (correo,))
        else:
            con.execute("INSERT OR REPLACE INTO intentos (correo, cuantos, desde) VALUES (?, 1, ?)", (correo, ahora))
        raise ErrorServidor("Correo o contraseña incorrectos.", 401)
    con.execute("DELETE FROM intentos WHERE correo = ?", (correo,))
    return _respuesta(con, cuenta["uid"], correo, False)


def salir(con: sqlite3.Connection, token: str | None):
    if token:
        con.execute("DELETE FROM sesiones WHERE huella = ?", (huella(token),))


def pedir_codigo(con: sqlite3.Connection, correo: str) -> tuple[str, str]:
    """Crea el código de 6 números para recuperar la contraseña. Devuelve (correo, código)."""
    correo = _normalizar(correo)
    if not CORREO_VALIDO.match(correo):
        raise ErrorServidor("Escribe el correo de tu cuenta.")
    if not con.execute("SELECT 1 FROM cuentas WHERE correo = ?", (correo,)).fetchone():
        raise ErrorServidor("No hay ninguna cuenta con ese correo.", 404)
    ahora = time.time()
    anterior = con.execute("SELECT pedido FROM recuperaciones WHERE correo = ?", (correo,)).fetchone()
    if anterior and ahora - anterior["pedido"] < 60:
        raise ErrorServidor("Ya te mandamos un código. Espera un minuto para pedir otro.", 429)
    codigo = f"{secrets.randbelow(1_000_000):06d}"
    con.execute(
        "INSERT OR REPLACE INTO recuperaciones (correo, huella, vence, pedido, intentos) VALUES (?, ?, ?, ?, 0)",
        (correo, huella(codigo), ahora + MINUTOS_CODIGO * 60, ahora),
    )
    return correo, codigo


def restablecer(con: sqlite3.Connection, correo: str, codigo: str, nueva: str) -> dict:
    """Cambia la contraseña con el código del correo y cierra las demás sesiones de esa cuenta."""
    correo = _normalizar(correo)
    fila = con.execute("SELECT * FROM recuperaciones WHERE correo = ?", (correo,)).fetchone()
    if not fila or time.time() > fila["vence"]:
        raise ErrorServidor("El código venció o no es válido. Pide uno nuevo.")
    if fila["intentos"] >= MAXIMO_INTENTOS:
        raise ErrorServidor("Demasiados intentos. Pide un código nuevo.", 429)
    if not hmac.compare_digest(huella((codigo or "").strip()), fila["huella"]):
        con.execute("UPDATE recuperaciones SET intentos = intentos + 1 WHERE correo = ?", (correo,))
        raise ErrorServidor("El código no es correcto. Revisa el correo.")
    _validar_contrasena(nueva)
    uid = con.execute("SELECT uid FROM cuentas WHERE correo = ?", (correo,)).fetchone()["uid"]
    con.execute("UPDATE cuentas SET clave = ? WHERE uid = ?", (cifrar_contrasena(nueva), uid))
    con.execute("DELETE FROM sesiones WHERE uid = ?", (uid,))
    con.execute("DELETE FROM recuperaciones WHERE correo = ?", (correo,))
    con.execute("DELETE FROM intentos WHERE correo = ?", (correo,))
    return _respuesta(con, uid, correo, False)
