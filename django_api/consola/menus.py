from .catalogo import MENU_PRINCIPAL, Menu
from .errores import ErrorCliente, OperacionCancelada, RespuestaInesperada
from .formularios import Formularios


class ConsolaAcademica:
    def __init__(self, cliente, terminal):
        self.cliente = cliente
        self.terminal = terminal
        self.formularios = Formularios(terminal, cliente)

    def ejecutar(self):
        try:
            self.mostrar_menu(MENU_PRINCIPAL, principal=True)
        except EOFError:
            self.terminal.mensaje("Fin de la entrada.", "advertencia")
        except KeyboardInterrupt:
            self.terminal.mensaje("Salida solicitada.", "advertencia")
        self.terminal.mensaje("Gracias por utilizar el sistema.")

    def mostrar_menu(self, menu, *, principal=False):
        while True:
            self.terminal.encabezado(menu.titulo)
            opciones = {str(i): opcion for i, opcion in enumerate(menu.opciones, 1)}
            for i, opcion in opciones.items():
                self.terminal.mensaje(f"{i}. {opcion.titulo}")
            self.terminal.mensaje("0. Salir" if principal else "0. Volver al menú principal")
            try:
                entrada = self.formularios.leer("Seleccione una opción: ")
            except (KeyboardInterrupt, OperacionCancelada):
                return
            if entrada == "0":
                return
            opcion = opciones.get(entrada)
            if opcion is None:
                self.terminal.mensaje("Opción inválida. Intenta nuevamente.", "advertencia")
            elif isinstance(opcion, Menu):
                self.mostrar_menu(opcion)
            else:
                self.ejecutar_accion(opcion)

    def ejecutar_accion(self, accion):
        self.terminal.encabezado(accion.titulo)
        if "{id}" in accion.ruta or accion.campos:
            self.terminal.mensaje("Escribe :cancelar o presiona Ctrl+C para volver.", "advertencia")
        enviando_cambio = False
        try:
            ruta = accion.ruta
            if "{id}" in ruta:
                recurso = ruta.split("/")[1]
                ruta = ruta.format(id=self.formularios.identificador(recurso))
            datos = None
            if accion.metodo == "DELETE":
                self.formularios.confirmar()
            elif accion.campos or accion.valores:
                actuales = None
                if accion.metodo in ("PUT", "PATCH") and accion.ruta.endswith("/{id}"):
                    actuales = self.cliente.solicitar("GET", ruta)
                    if not isinstance(actuales, dict):
                        raise RespuestaInesperada("La API no devolvió el registro que se va a editar.")
                datos = self.formularios.completar(accion.campos, actuales)
                datos.update(accion.valores)

            enviando_cambio = accion.metodo != "GET"
            respuesta = self.cliente.solicitar(accion.metodo, ruta, datos)
            if accion.metodo != "DELETE":
                self.terminal.presentar(accion.salida, respuesta)
            if accion.metodo != "GET":
                self.terminal.mensaje("Operación completada correctamente.", "exito")
        except OperacionCancelada:
            self.terminal.mensaje("Operación cancelada.", "advertencia")
        except KeyboardInterrupt:
            if enviando_cambio:
                self.terminal.mensaje("Solicitud interrumpida. Consulta el registro para confirmar su estado.",
                                      "advertencia")
            else:
                self.terminal.mensaje("Operación cancelada.", "advertencia")
        except ErrorCliente as error:
            self.terminal.error(error)
