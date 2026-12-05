class ErrorCliente(Exception):
    """Error recuperable al comunicarse con la API."""


class ErrorAPI(ErrorCliente):
    def __init__(self, estado, mensaje, detalles=None):
        self.estado = estado
        self.detalles = detalles
        super().__init__(f"HTTP {estado}. {mensaje}")


class RespuestaInesperada(ErrorCliente):
    pass


class OperacionCancelada(Exception):
    pass
