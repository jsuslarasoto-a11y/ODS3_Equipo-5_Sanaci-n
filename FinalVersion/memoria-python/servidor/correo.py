"""Correos del servidor: el código para crear una contraseña nueva, enviado con Gmail.

Gmail pide una "contraseña de aplicación" (16 letras) en lugar de la contraseña normal de la cuenta;
se crea en myaccount.google.com → Seguridad → Contraseñas de aplicaciones (requiere tener activada la
verificación en dos pasos). Ver docs/PUBLICAR-SERVIDOR.md.

Si el correo no está configurado, el código se escribe en la consola del servidor: sirve para probar
en tu computadora sin mandar correos de verdad.
"""

import smtplib
from email.message import EmailMessage


def correo_configurado(gmail: dict) -> bool:
    usuario, clave = gmail.get("usuario", ""), gmail.get("contrasena_app", "")
    return "@" in usuario and bool(clave) and "PEGA AQUI" not in clave


def enviar_codigo(destino: str, codigo: str, gmail: dict):
    if not correo_configurado(gmail):
        print(f"[Correo sin configurar] Código para {destino}: {codigo}", flush=True)
        return
    mensaje = EmailMessage()
    mensaje["Subject"] = f"{codigo} es tu código de Memoria Cuidador"
    mensaje["From"] = f"Memoria Cuidador <{gmail['usuario']}>"
    mensaje["To"] = destino
    mensaje.set_content(
        "Hola:\n\n"
        f"Tu código para crear una contraseña nueva en Memoria Cuidador es:\n\n    {codigo}\n\n"
        "Vence en 30 minutos. Si tú no lo pediste, ignora este correo: tu contraseña no cambia.\n"
    )
    # Puerto 587 con cifrado TLS: es el que PythonAnywhere deja usar a las cuentas gratuitas (solo con Gmail).
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as conexion:
        conexion.starttls()
        conexion.login(gmail["usuario"], gmail["contrasena_app"].replace(" ", ""))
        conexion.send_message(mensaje)
