from datetime import date
from io import StringIO
from unittest.mock import patch
from api.excepciones import Conflicto, DatosInvalidos, RecursoNoEncontrado
from tests.api_rest import BasePruebasAPI
from tests.integracion.test_api_mysql import BaseIntegracionAPI
from personas.aprendices import Aprendiz
from cursos.curso import Curso
from inscripciones.inscripcion import Inscripcion
from calificaciones.calificacion import Calificacion
from main import menu_inscripciones


class TestCRUDInscripciones(BasePruebasAPI):
    def setUp(self):
        super().setUp()
        a = Aprendiz("Ana", 123456, 20, "3001234567", "ana@example.com", "Calle 1")
        c = Curso("C1", "Python", "Curso", 40, "titulada")
        self.sistema.registrar_aprendiz(a)
        self.sistema.registrar_curso(c)
        self.i = Inscripcion("I1", a, c, fecha_inscripcion=date(2025, 1, 1))
        self.sistema.registrar_inscripcion(self.i)
        self.ruta = "/inscripciones/I1"
        self.datos = {"fecha_inscripcion": "2025-02-01"}

    def test_actualizar(self):
        self.verificar_respuesta(self.solicitar("PUT", self.ruta, self.datos), 200)
        self.assertIs(self.sistema.buscar_inscripcion("I1"), self.i)
        self.assertEqual(self.i.fecha_inscripcion, date(2025, 2, 1))

    def test_fecha_invalida(self):
        with self.assertRaises(DatosInvalidos):
            self.solicitar("PUT", self.ruta, {"fecha_inscripcion": "2025-02-30"})

    def test_codigo_inmutable(self):
        with self.assertRaises(DatosInvalidos):
            self.solicitar("PUT", self.ruta, dict(self.datos, codigo="I2"))

    def test_actualizar_inexistente(self):
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("PUT", "/inscripciones/I2", self.datos)

    def test_eliminar(self):
        self.verificar_respuesta(self.solicitar("DELETE", self.ruta), 200)
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("DELETE", self.ruta)
        self.assertIsNotNone(self.sistema.buscar_aprendiz(123456))
        self.assertIsNotNone(self.sistema.buscar_curso("C1"))

    def test_eliminar_con_nota(self):
        self.sistema.registrar_calificacion(Calificacion("N1", self.i, 4.0))
        with self.assertRaises(Conflicto):
            self.solicitar("DELETE", self.ruta)

    def test_cancelada(self):
        self.sistema.cancelar_inscripcion("I1")
        with self.assertRaises(Conflicto):
            self.solicitar("PUT", self.ruta, self.datos)
        with self.assertRaises(Conflicto):
            self.solicitar("DELETE", self.ruta)

    def test_consola(self):
        with patch("builtins.input", side_effect=["8", "I1", "2025-02-01", "9", "I1", "n", "0"]), patch("sys.stdout", new_callable=StringIO):
            menu_inscripciones(self.sistema)
        self.assertEqual(self.i.fecha_inscripcion, date(2025, 2, 1))
        self.assertIsNotNone(self.sistema.buscar_inscripcion("I1"))


class TestCRUDInscripcionesMySQL(BaseIntegracionAPI):
    def test_actualizar_eliminar(self):
        self.preparar_inscripcion_api()
        ruta = f"/inscripciones/{self.codigo_inscripcion}"
        datos = {"fecha_inscripcion": "2025-02-01"}
        self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        actual = self.verificar_http(self.solicitar_http("GET", ruta), 200)
        self.assertEqual(actual["fecha_inscripcion"], datos["fecha_inscripcion"])
        self.verificar_http(self.solicitar_http("DELETE", ruta), 200)
        self.verificar_http(self.solicitar_http("GET", ruta), 404, False)

    def test_eliminar_con_notas(self):
        self.preparar_calificaciones_api()
        self.verificar_http(self.solicitar_http("DELETE", f"/inscripciones/{self.codigo_inscripcion}"), 409, False)

    def test_cancelada(self):
        self.preparar_inscripcion_api()
        ruta = f"/inscripciones/{self.codigo_inscripcion}"
        self.verificar_http(self.solicitar_http("PATCH", ruta + "/estado", {"estado": "Cancelada"}), 200)
        self.verificar_http(self.solicitar_http("PUT", ruta, {"fecha_inscripcion": "2025-02-01"}), 409, False)
        self.verificar_http(self.solicitar_http("DELETE", ruta), 409, False)
