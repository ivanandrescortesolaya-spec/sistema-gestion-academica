import re
from decimal import Decimal
from urllib.request import build_opener

from django.db import connection
from django.test import LiveServerTestCase

from consola.catalogo import MENU_PRINCIPAL, Menu
from consola.http import ClienteHTTP, SinRedirecciones
from consola.tests.test_unidad import operaciones_menu, simular


class ConsolaEnMySQLTests(LiveServerTestCase):
    host = "127.0.0.1"

    def setUp(self):
        super().setUp()
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE()")
            nombre_bd = cursor.fetchone()[0]
        self.assertEqual(connection.vendor, "mysql")
        self.assertEqual(nombre_bd, connection.settings_dict["TEST"]["NAME"])
        self.assertTrue(nombre_bd.endswith("_test"))
        self.base = f"{self.live_server_url}/api/v1"
        self.peticion = None
        self.verificadas = set()
        self.opciones_verificadas = set()
        abrir = build_opener(SinRedirecciones()).open

        def registrar(peticion, *, timeout):
            self.peticion = (peticion.method, peticion.full_url.removeprefix(self.base))
            return abrir(peticion, timeout=timeout)

        self.http = ClienteHTTP(self.base, abrir=registrar)

    def accion(self, modulo, opcion, *entradas, error=None):
        menu = MENU_PRINCIPAL.opciones[modulo - 1]
        accion = menu.opciones[opcion - 1] if isinstance(menu, Menu) else menu
        prefijo = [str(modulo), str(opcion)] if isinstance(menu, Menu) else [str(modulo)]
        regreso = ["0", "0"] if isinstance(menu, Menu) else ["0"]
        self.peticion = None
        salida = simular(self.http, [*prefijo, *entradas, *regreso])
        patron = re.escape(accion.ruta).replace(r"\{id\}", "[^/]+")
        self.assertIsNotNone(self.peticion, salida)
        self.assertEqual(self.peticion[0], accion.metodo, salida)
        self.assertRegex(self.peticion[1], f"^{patron}$", salida)
        if error is None:
            self.assertNotIn("HTTP ", salida)
            self.assertNotIn("Operación cancelada.", salida)
            self.assertNotIn("respuesta inesperada", salida)
            self.assertNotIn("La API no devolvió", salida)
            self.assertNotIn("La respuesta de la API no contiene", salida)
            if accion.metodo != "GET":
                self.assertIn("Operación completada correctamente.", salida)
            self.verificadas.add((accion.metodo, accion.ruta))
            self.opciones_verificadas.add((modulo, opcion) if isinstance(menu, Menu) else (modulo,))
        else:
            self.assertIn(f"HTTP {error}", salida)
        return salida

    def indice(self, recurso, campo, valor):
        datos = self.http.solicitar("GET", f"/{recurso}")
        return str(next(i for i, registro in enumerate(datos, 1) if registro[campo] == valor))

    def test_flujo_interactivo_cubre_el_contrato_completo_por_http(self):
        self.assertIn("operativo", self.accion(9, 1))
        self.accion(1, 1, "101", "Ada", "40", "20", "Ingeniería", "Datos")
        self.accion(1, 2)
        self.accion(1, 3, "101")
        self.accion(1, 4, "101", "Ada María", "", "", "", "")
        segundo = {"documento": "102", "nombre": "Elena", "edad": 42, "codigo": 21,
                   "profesion": "Ingeniería", "especialidad": "Datos"}
        self.http.solicitar("POST", "/profesores", segundo)
        self.accion(1, 1, "101", "Ada María", "40", "20", "Ingeniería", "Datos", error=409)

        self.accion(2, 1, "201", "Luis", "23", "3001234567", "luis@example.test", "Calle 1")
        self.accion(2, 2)
        self.accion(2, 3, "201")
        self.accion(2, 4, "201", "", "", "", "", "Calle 2")

        self.accion(4, 1, "mixta", "Presencial y virtual")
        self.accion(4, 2)
        modalidad = next(registro for registro in self.http.solicitar("GET", "/modalidades")
                         if registro["nombre"] == "mixta")
        id_modalidad = str(modalidad["id"])
        self.accion(4, 3, id_modalidad)
        self.accion(4, 4, id_modalidad, "", ":vaciar")

        seleccion = self.indice("modalidades", "nombre", "mixta")
        self.accion(3, 1, "PY", "Python", "Programación", "40", seleccion)
        self.accion(3, 2)
        self.accion(3, 3, "PY")
        self.accion(3, 4, "PY", "", "", "60", "")
        self.accion(3, 6, "PY", self.indice("profesores", "documento", "101"))
        self.accion(3, 6, "PY", self.indice("profesores", "documento", "102"))
        self.accion(4, 5, id_modalidad, "s", error=409)

        self.accion(5, 1, "IN1", "1", "1", "2025-01-01")
        self.accion(5, 1, "IN2", "1", "1", "", error=409)
        self.accion(5, 2)
        self.accion(5, 3, "IN1")
        self.accion(5, 4, "IN1", "2025-01-02")

        self.assertIn("Pendiente", self.accion(5, 10, "IN1"))
        self.accion(5, 9, "IN1", error=422)
        self.accion(6, 1, "N1", "1", "5,01", "", error=422)
        for codigo, nota in (("N1", "4"), ("N2", "3"), ("N3", "2")):
            self.accion(6, 1, codigo, "1", nota, "")
        self.accion(6, 2)
        self.accion(6, 3, "N1")
        self.accion(6, 4, "N2", "4,00")

        for opcion in (6, 7):
            self.accion(1, opcion, "102")
        for opcion in (6, 7, 8, 9):
            self.accion(2, opcion, "201")
        for opcion in (7, 8, 9, 10):
            self.accion(3, opcion, "PY")
        self.accion(5, 8, "IN1")
        self.assertIn("3.33", self.accion(5, 9, "IN1"))
        self.assertIn("Aprobado", self.accion(5, 10, "IN1"))
        self.accion(8, 1)
        self.assertIn("3.33", self.accion(8, 2))
        for opcion, esperado in ((3, "3.33"), (4, "4.00"), (5, "2.00")):
            self.assertIn(esperado, self.accion(8, opcion))
        for opcion, codigo in ((1, "PY"), (2, "201"), (3, "IN1")):
            self.assertIn("Aprobado", self.accion(7, opcion, codigo))
        self.assertIn("3.33", self.accion(7, 4, "IN1"))
        for opcion, codigo in ((6, "PY"), (7, "201"), (8, "IN1")):
            self.assertIn("Aprobado", self.accion(8, opcion, codigo))

        otro_cliente = ClienteHTTP(self.base)
        curso = otro_cliente.solicitar("GET", "/cursos/PY")
        self.assertEqual(curso["duracion_horas"], 60)
        self.assertEqual(curso["profesor"]["documento"], "102")
        nota = otro_cliente.solicitar("GET", "/calificaciones/N2")
        self.assertEqual(nota["nota"], Decimal("4.0"))
        self.assertEqual(nota["inscripcion"]["fecha_inscripcion"], "2025-01-02")

        self.accion(3, 5, "PY", "s", error=409)
        self.accion(5, 5, "IN1", "s", error=409)
        for codigo in ("N1", "N2", "N3"):
            self.accion(6, 5, codigo, "sí")
        self.accion(5, 5, "IN1", "sí")
        self.accion(3, 5, "PY", "sí")
        self.accion(4, 5, id_modalidad, "sí")
        self.accion(1, 5, "101", "sí")
        self.accion(1, 5, "102", "sí")
        self.accion(2, 5, "201", "sí")
        self.accion(2, 3, "201", error=404)

        self.http.solicitar("POST", "/aprendices", {
            "documento": "201", "nombre": "Luis", "edad": 23,
            "telefono": "3001234567", "correo": "luis@example.test", "direccion": "Calle 2",
        })
        self.http.solicitar("POST", "/modalidades", {"nombre": "estados"})
        for codigo in ("IN3", "IN4"):
            self.http.solicitar("POST", "/cursos", {
                "codigo": codigo, "nombre": "Estados", "descripcion": "Curso de prueba",
                "duracion_horas": 20, "modalidad": "estados",
            })
            self.http.solicitar("POST", "/inscripciones", {
                "codigo": codigo, "documento_aprendiz": "201", "codigo_curso": codigo,
            })
        self.assertIn("Cancelada", self.accion(5, 6, "IN3"))
        self.assertIn("Finalizada", self.accion(5, 7, "IN4"))
        self.accion(5, 7, "IN3", error=409)
        self.accion(6, 1, "N4", self.indice("inscripciones", "codigo", "IN4"), "4", "", error=409)

        respuesta = self.client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
        self.assertEqual(respuesta.status_code, 200)
        publicadas = {(metodo.upper(), re.sub(r"\{[^}]+\}", "{id}", ruta.removeprefix("/api/v1")))
                      for ruta, operaciones in respuesta.json()["paths"].items() for metodo in operaciones}
        self.assertEqual(len(publicadas), 48)
        self.assertEqual(self.verificadas, publicadas)
        opciones = {ubicacion for ubicacion, _ in operaciones_menu(MENU_PRINCIPAL)}
        self.assertEqual(self.opciones_verificadas, opciones)
