"""Aviso de privacidad de Memoria y Memoria Cuidador.

Memoria guarda datos personales sensibles (salud y ubicación de una persona vulnerable), así que
antes de usarla se pide aceptar este aviso:
- el cuidador lo acepta al crear su cuenta (y se vuelve a pedir si el aviso cambia de versión);
- quien registra a la persona cuidada confirma que tiene su consentimiento o el de su tutor;
- en el aparato del paciente se muestra un resumen en palabras sencillas.

El nombre y el correo del responsable se escriben en config.json ("privacidad"). Este texto es una
base para un proyecto escolar: antes de usar la app con personas reales, que lo revise un profesor
o un abogado.
"""

from .config import CORREO_PRIVACIDAD, RESPONSABLE_DATOS

# Si cambias el aviso, cambia la versión: a los cuidadores se les volverá a pedir que lo acepten.
VERSION_AVISO = "2026-11-12"


def aviso_completo() -> list[tuple[str, str]]:
    """El aviso de privacidad integral: [(título, texto), …]."""
    return [
        ("Quién es responsable de tus datos",
         f"{RESPONSABLE_DATOS} es responsable del tratamiento de los datos personales que se guardan en las "
         f"apps Memoria y Memoria Cuidador. Para cualquier duda o solicitud escribe a {CORREO_PRIVACIDAD}."),
        ("Qué datos guardamos",
         "De los cuidadores: nombre, teléfono, correo y contraseña (la contraseña se guarda cifrada; nadie puede "
         "leerla). De la persona cuidada: nombre, foto, teléfono, contacto principal, domicilio, ubicación y "
         "recorrido del día, nivel de batería de su celular, medicamentos con sus horarios y tomas, actividades de "
         "su agenda, alertas de ayuda y las notas que escribe el equipo. De sus familiares: nombre, foto, "
         "parentesco, edad, teléfono y notas para ayudarle a recordarlos."),
        ("Datos personales sensibles",
         "El estado de salud (por ejemplo, el diagnóstico de Alzheimer y los medicamentos) y la ubicación son datos "
         "sensibles. Solo se guardan con el consentimiento expreso de la persona o de su representante legal, que "
         "lo otorga el familiar que la registra en la app."),
        ("Para qué los usamos",
         "Solo para ayudar a cuidar a la persona: recordarle sus medicinas y actividades, ayudarle a reconocer a su "
         "familia, avisar al equipo de cuidado cuando pide ayuda, sale de su zona segura o su celular se queda sin "
         "batería, y mostrar su ubicación a su equipo. No usamos los datos para publicidad ni los vendemos."),
        ("Quién puede verlos",
         "Solo las personas del equipo de cuidado de cada paciente y el aparato vinculado de la persona. Los "
         "familiares y médicos pueden cambiar los datos; los vecinos y amigos solo pueden verlos. No compartimos "
         "los datos con nadie más, salvo los servicios que hacen funcionar la app: el servidor donde se guarda la "
         "base de datos y Gmail, que se usa solo para mandar el código cuando alguien olvida su contraseña. Si tocas "
         "«Cómo llegar» o «WhatsApp», se abre esa app con la ubicación o el mensaje."),
        ("Tus derechos",
         "Puedes pedir acceder a tus datos, corregirlos, cancelarlos u oponerte a su uso (derechos ARCO), y "
         f"revocar tu consentimiento, escribiendo a {CORREO_PRIVACIDAD}. Dentro de la app también puedes "
         "corregir datos, borrar familiares, medicinas y actividades, salir de un equipo de cuidado y desvincular "
         "el celular de la persona."),
        ("Cómo los protegemos",
         "Las contraseñas se guardan cifradas, cada petición a la base de datos se identifica con la sesión de "
         "quien la hace y el servidor revisa en cada una si esa persona tiene permiso de ver o cambiar el dato."),
        ("Cambios a este aviso",
         f"Si este aviso cambia, la app te lo mostrará otra vez para que lo aceptes. Versión del {VERSION_AVISO}."),
    ]


def resumen_paciente() -> list[str]:
    """Lo mismo, en frases cortas para la persona con Alzheimer."""
    return [
        "Esta app guarda tu nombre, tu foto, tus medicinas, tu agenda y dónde estás.",
        "Solo lo ve tu familia y las personas que te cuidan.",
        "Sirve para recordarte tus cosas y para que te ayuden si lo necesitas.",
        "Tu familia aceptó este aviso por ti cuando te registró.",
        f"Si tienes dudas, tu familia puede escribir a {CORREO_PRIVACIDAD}.",
    ]
