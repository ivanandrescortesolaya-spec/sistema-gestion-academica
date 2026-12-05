import json
from contextlib import redirect_stderr
from decimal import Decimal
from io import BytesIO, StringIO
from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch
from urllib.error import HTTPError, URLError

from consola.catalogo import MENU_PRINCIPAL, Menu
from consola.configuracion import Configuracion
from consola.errores import ErrorAPI, ErrorCliente, RespuestaInesperada
from consola.http import ClienteHTTP
from consola.menus import ConsolaAcademica
from consola.presentacion import Terminal


BASE = "http://127.0.0.1:8000/api/v1"


def simular(cliente, entradas):
    salida = []
    guion = iter(entradas)

    def leer(_):
        entrada = next(guion)
        if isinstance(entrada, BaseException):
            raise entrada
        return entrada

    ConsolaAcademica(cliente, Terminal(leer=leer, escribir=salida.append, ancho=120)).ejecutar()
    return "\n".join(salida)


def operaciones_menu(menu, prefijo=()):
    for numero, opcion in enumerate(menu.opciones, 1):
        ubicacion = (*prefijo, numero)
        if isinstance(opcion, Menu):
            yield from operaciones_menu(opcion, ubicacion)
        else:
            yield ubicacion, opcion


class ClienteHTTPTests(TestCase):
    def test_envia_metodo_url_encabezados_y_decimal_exacto(self):
        abrir = MagicMock()
        respuesta = abrir.return_value.__enter__.return_value
        respuesta.status = 201
        respuesta.read.return_value = '{"exito":true,"mensaje":"OK","datos":{"nota":4.25}}'.encode()
        cliente = ClienteHTTP(BASE + "/", timeout=3, abrir=abrir)
        datos = {"codigo": "NOTA-1", "nota": Decimal("4.250000000000000001")}
        self.assertEqual(cliente.solicitar("POST", "/calificaciones", datos), {"nota": Decimal("4.25")})
        peticion = abrir.call_args.args[0]
        self.assertEqual(peticion.full_url, f"{BASE}/calificaciones")
        self.assertEqual(peticion.method, "POST")
        self.assertEqual(peticion.headers, {"Accept": "application/json", "Content-type": "application/json"})
        self.assertEqual(json.loads(peticion.data, parse_float=Decimal), datos)
        self.assertEqual(abrir.call_args.kwargs, {"timeout": 3})

    def test_conserva_mensaje_y_detalles_de_errores_de_api(self):
        for estado, mensaje in ((404, "No encontrado"), (409, "Inscripción inactiva"),
                                (422, "Datos inválidos"), (503, "Base de datos temporalmente no disponible.")):
            with self.subTest(estado=estado):
                cuerpo = json.dumps({"exito": False, "mensaje": mensaje, "datos": None,
                                     "errores": {"nota": ["Valor fuera del rango"]}}).encode()
                error = HTTPError(BASE, estado, "Error", {}, BytesIO(cuerpo))
                cliente = ClienteHTTP(BASE, abrir=Mock(side_effect=error))
                with self.assertRaises(ErrorAPI) as contexto:
                    cliente.solicitar("GET", "/salud")
                self.assertEqual(contexto.exception.estado, estado)
                self.assertIn(mensaje, str(contexto.exception))
                self.assertEqual(contexto.exception.detalles["nota"], ["Valor fuera del rango"])

    def test_respuestas_inesperadas_y_errores_de_red(self):
        abrir = MagicMock()
        respuesta = abrir.return_value.__enter__.return_value
        respuesta.status = 200
        cliente = ClienteHTTP(BASE, abrir=abrir)
        for contenido in (b"<html>", b"[]", b'{"datos": []}'):
            with self.subTest(contenido=contenido):
                respuesta.read.return_value = contenido
                with self.assertRaises(RespuestaInesperada):
                    cliente.solicitar("GET", "/salud")
        abrir.side_effect = HTTPError(BASE, 500, "Error", {}, BytesIO(b"<html>"))
        with self.assertRaisesRegex(ErrorAPI, "mensaje de error válido"):
            cliente.solicitar("GET", "/salud")
        for error, mensaje in ((URLError(ConnectionRefusedError()), "No se pudo conectar"),
                               (URLError(TimeoutError()), "tiempo de espera"),
                               (TimeoutError(), "tiempo de espera")):
            abrir.side_effect = error
            with self.assertRaisesRegex(ErrorCliente, mensaje):
                cliente.solicitar("GET", "/salud")

    @patch.dict("os.environ", {"ACADEMICO_API_URL": "http://localhost:9000/api/v1/",
                              "ACADEMICO_API_TIMEOUT": "2", "NO_COLOR": ""})
    def test_configuracion_desde_entorno_y_argumentos(self):
        self.assertEqual(Configuracion.desde_argumentos([]),
                         Configuracion("http://localhost:9000/api/v1", 2, False))
        self.assertEqual(Configuracion.desde_argumentos(["--url", BASE, "--timeout", "5"]),
                         Configuracion(BASE, 5, False))

    def test_rechaza_configuracion_incompatible_con_http_antes_de_abrir_el_menu(self):
        casos = (
            (["--url", f"{BASE}/versión"], "estar codificada en ASCII"),
            (["--timeout", "1e100"], "El tiempo de espera debe ser"),
        )
        for argumentos, mensaje in casos:
            with self.subTest(argumentos=argumentos), redirect_stderr(StringIO()) as salida:
                with self.assertRaises(SystemExit) as error:
                    Configuracion.desde_argumentos(argumentos)
                self.assertEqual(error.exception.code, 2)
                self.assertIn(mensaje, salida.getvalue())


class ConsolaTests(TestCase):
    def test_matriz_de_48_operaciones_distintas(self):
        esperadas = {("GET", "/salud"), ("GET", "/reportes/resumen"), ("GET", "/reportes/calificaciones")}
        relaciones = {
            "profesores": ("cursos", "aprendices"),
            "aprendices": ("cursos", "inscripciones", "calificaciones", "rendimiento"),
            "cursos": ("aprendices", "inscripciones", "calificaciones", "rendimiento"),
            "modalidades": (),
            "inscripciones": ("calificaciones", "rendimiento", "promedio"),
            "calificaciones": (),
        }
        for recurso, sufijos in relaciones.items():
            base = f"/{recurso}"
            detalle = base + "/{id}"
            edicion = "PATCH" if recurso == "calificaciones" else "PUT"
            esperadas.update({("GET", base), ("POST", base), ("GET", detalle),
                              (edicion, detalle), ("DELETE", detalle)})
            esperadas.update(("GET", f"{detalle}/{sufijo}") for sufijo in sufijos)
        esperadas.update({("PUT", "/cursos/{id}/profesor"), ("PATCH", "/inscripciones/{id}/estado")})
        operaciones = list(operaciones_menu(MENU_PRINCIPAL))
        self.assertEqual({(accion.metodo, accion.ruta) for _, accion in operaciones}, esperadas)
        self.assertEqual(len(esperadas), 48)
        self.assertEqual(
            {accion.valores for _, accion in operaciones if accion.ruta == "/inscripciones/{id}/estado"},
            {(("estado", "Cancelada"),), (("estado", "Finalizada"),)},
        )

    def test_altas_edicion_y_borrado_con_confirmacion(self):
        profesor = {"documento": "12345678901234567890", "nombre": "Ada", "edad": 40,
                    "codigo": 20, "profesion": "Ingeniería", "especialidad": "Datos"}
        cliente = Mock()
        cliente.solicitar.side_effect = [profesor, [profesor], profesor, profesor, profesor, None]
        doc = profesor["documento"]
        entradas = ["1", "1", doc, "Ada", "inválida", "40", "20", "Ingeniería", "Datos",
                    "2", "3", doc, "4", doc, "Ada María", "", "", "", "", "5", doc, "s", "0", "0"]
        salida = simular(cliente, entradas)
        ruta = f"/profesores/{doc}"
        actual = {clave: valor for clave, valor in profesor.items() if clave != "documento"}
        self.assertEqual([llamada.args for llamada in cliente.solicitar.call_args_list],
                         [("POST", "/profesores", profesor), ("GET", "/profesores", None), ("GET", ruta, None),
                          ("GET", ruta), ("PUT", ruta, actual | {"nombre": "Ada María"}),
                          ("DELETE", ruta, None)])
        self.assertIn("Escribe un número entero.", salida)
        self.assertIn("Ingeniería", salida)

    def test_selectores_construyen_relaciones_y_nota_exacta(self):
        inscripcion = {"codigo": "INS-1", "aprendiz": {"nombre": "Ada"}, "curso": {"codigo": "PY"}, "estado": "Activa"}
        cliente = Mock()
        cliente.solicitar.side_effect = [[inscripcion], {"codigo": "N1", "inscripcion": inscripcion,
                                                          "nota": 4, "fecha": "2026-01-01"}]
        salida = simular(cliente, ["6", "1", "N1", "99", "1", "4,00", "", "0", "0"])
        cliente.solicitar.assert_any_call("GET", "/inscripciones")
        cliente.solicitar.assert_called_with("POST", "/calificaciones",
                                            {"codigo": "N1", "codigo_inscripcion": "INS-1", "nota": Decimal("4.00")})
        self.assertIn("Selecciona un número", salida)
        self.assertIn("4.00", salida)

    def test_navega_y_se_recupera_de_errores_y_cancelaciones(self):
        cliente = Mock()
        cliente.solicitar.side_effect = [
            ErrorAPI(409, "Conflicto", {"documento": ["Dato duplicado"]}),
            ErrorCliente("No se pudo conectar con la API."), [],
            {"servicio": "Académico", "version": "1", "estado": "Disponible"},
        ]
        entradas = ["99", "1", "1", ":cancelar", "5", "123", "n", "1", KeyboardInterrupt(),
                    "3", "999", "2", "2", "0", "9", EOFError()]
        salida = simular(cliente, entradas)
        self.assertEqual(cliente.solicitar.call_count, 4)
        for texto in ("Opción inválida", "Operación cancelada", "HTTP 409", "Dato duplicado",
                      "No se pudo conectar", "No hay registros", "Disponible", "Fin de la entrada"):
            self.assertIn(texto, salida)

    def test_detalle_inesperado_no_intenta_actualizar(self):
        cliente = Mock()
        cliente.solicitar.return_value = []
        salida = simular(cliente, ["1", "4", "123", "0", "0"])
        cliente.solicitar.assert_called_once_with("GET", "/profesores/123")
        self.assertIn("registro que se va a editar", salida)
