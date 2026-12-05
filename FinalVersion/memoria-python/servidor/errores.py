"""El error que el servidor le contesta a las apps, con un mensaje en español."""


class ErrorServidor(Exception):
    def __init__(self, mensaje: str, estado: int = 400):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.estado = estado  # código HTTP: 400 dato inválido, 401 sin sesión, 403 sin permiso…


SIN_PERMISO = "No tienes permiso para ver o cambiar estos datos."
SIN_SESION = "La sesión venció. Vuelve a iniciar sesión."
