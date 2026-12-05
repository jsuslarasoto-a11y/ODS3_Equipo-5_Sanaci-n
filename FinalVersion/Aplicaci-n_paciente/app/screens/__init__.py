# Aquí se juntan todas las pantallas en un diccionario: nombre -> función
from app.screens import inicio, quien_soy, mi_dia, familia, pastillas, ayuda, editores

PANTALLAS = {
    "inicio": inicio.pantalla,
    "quien_soy": quien_soy.pantalla,
    "mi_dia": mi_dia.pantalla,
    "mi_familia": familia.pantalla,
    "mis_pastillas": pastillas.pantalla,
    "necesito_ayuda": ayuda.pantalla,
    "editar_perfil": editores.editar_perfil,
}
