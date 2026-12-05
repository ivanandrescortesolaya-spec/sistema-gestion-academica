from consola.configuracion import Configuracion
from consola.http import ClienteHTTP
from consola.menus import ConsolaAcademica
from consola.presentacion import Terminal


def main():
    configuracion = Configuracion.desde_argumentos()
    cliente = ClienteHTTP(configuracion.url, configuracion.timeout)
    ConsolaAcademica(cliente, Terminal.interactiva(configuracion.color)).ejecutar()


if __name__ == "__main__":
    main()
