from decimal import Decimal, InvalidOperation
from urllib.parse import quote

from .errores import OperacionCancelada, RespuestaInesperada
from .presentacion import mostrar_valor, registros, valor_de


SIN_VALOR = object()


class Formularios:
    def __init__(self, terminal, cliente):
        self.terminal = terminal
        self.cliente = cliente

    def leer(self, mensaje):
        valor = self.terminal.leer(mensaje).strip()
        if valor.casefold() == ":cancelar":
            raise OperacionCancelada
        return valor

    def identificador(self, recurso):
        nombre = {"profesores": "Documento del profesor", "aprendices": "Documento del aprendiz",
                  "modalidades": "ID de modalidad"}.get(recurso, "Código")
        while True:
            valor = self.leer(f"{nombre}: ")
            if valor and valor not in (".", "..") and "/" not in valor and "\\" not in valor:
                return quote(valor, safe="")
            self.terminal.mensaje("Escribe un identificador sin separadores de ruta.", "advertencia")

    def confirmar(self):
        respuesta = self.leer("¿Confirmas la eliminación? [s/N]: ").casefold()
        if respuesta not in ("s", "sí", "si"):
            raise OperacionCancelada

    def completar(self, campos, anteriores=None):
        datos = {}
        for campo in campos:
            anterior = SIN_VALOR if anteriores is None else valor_de(anteriores, campo.clave)
            if campo.referencia is not None:
                valor = self.seleccionar(campo, anterior)
            else:
                valor = self.solicitar_campo(campo, anterior)
            if valor is not SIN_VALOR:
                datos[campo.clave] = valor
        return datos

    def solicitar_campo(self, campo, anterior):
        sugerencia = ""
        if anterior is not SIN_VALOR:
            sugerencia = f" [{mostrar_valor(anterior)}]"
            if campo.opcional:
                sugerencia += " (:vaciar para borrar)"
        elif campo.opcional:
            sugerencia = " (opcional)"
        while True:
            valor = self.leer(f"{campo.etiqueta}{sugerencia}: ")
            if not valor:
                if anterior is not SIN_VALOR or campo.opcional:
                    return anterior
                self.terminal.mensaje("Escribe un valor o usa :cancelar.", "advertencia")
                continue
            if valor == ":vaciar" and campo.opcional and anterior is not SIN_VALOR:
                return ""
            try:
                if campo.tipo == "entero":
                    return int(valor)
                if campo.tipo == "decimal":
                    numero = Decimal(valor.replace(",", "."))
                    if not numero.is_finite():
                        raise InvalidOperation
                    return numero
                return valor
            except (ValueError, InvalidOperation):
                esperado = "un número entero" if campo.tipo == "entero" else "un número decimal"
                self.terminal.mensaje(f"Escribe {esperado}.", "advertencia")

    def seleccionar(self, campo, anterior):
        referencia = campo.referencia
        elementos = registros(self.cliente.solicitar("GET", f"/{referencia.recurso}"), listado=True)
        if not elementos:
            self.terminal.mensaje(f"No hay registros disponibles en {referencia.recurso}.", "advertencia")
            raise OperacionCancelada
        self.terminal.mensaje(campo.etiqueta, "titulo")
        self.terminal.selector(referencia.recurso, elementos)
        sugerencia = " (0 para cancelar)"
        if anterior is not SIN_VALOR:
            sugerencia = f" (Enter conserva {mostrar_valor(anterior)}; 0 cancela)"
        while True:
            entrada = self.leer(f"Selecciona una opción{sugerencia}: ")
            if entrada == "0":
                raise OperacionCancelada
            if not entrada and anterior is not SIN_VALOR:
                return anterior
            try:
                numero = int(entrada)
            except ValueError:
                numero = 0
            if 1 <= numero <= len(elementos):
                valor = valor_de(elementos[numero - 1], referencia.clave)
                if type(valor) not in (str, int):
                    raise RespuestaInesperada("El registro seleccionado no tiene un identificador válido.")
                return valor
            self.terminal.mensaje("Opción inválida. Selecciona un número de la tabla.", "advertencia")
