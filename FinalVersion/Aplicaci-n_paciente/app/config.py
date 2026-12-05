# Constantes y configuración de la app
import os

# --- Dónde se guardan los datos ---
# Si la app está en el celular, usa su carpeta de datos; si no, la carpeta actual
ARCHIVO = os.path.join(os.getenv("FLET_APP_STORAGE_DATA", "."), "datos_paciente.json")

# Datos que se usan la primera vez que se abre la app (después los cambia el usuario)
DATOS_INICIALES = {
    "nombre": "María López",
    "edad": "78",
    "ciudad": "León, Guanajuato",
    "emergencia": [{"nombre": "Ana López", "tel": "477 123 4567"}],
    "familiares": [{"nombre": "Ana López", "parentesco": "Hija", "tel": "477 123 4567"}],
    "pastillas": [{"nombre": "Pastilla 1", "hora": "8:00 am", "dosis": "1 tableta"}],
    "actividades": [{"texto": "Desayunar"}, {"texto": "Caminar un rato"}],
}

# Nombres de días y meses en español (datetime los da en inglés)
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
