from io import StringIO
from unittest.mock import patch
from api.excepciones import Conflicto, RecursoNoEncontrado
from tests.api_rest import BasePruebasAPI
from tests.integracion.test_api_mysql import BaseIntegracionAPI
from personas.aprendices import Aprendiz
from cursos.curso import Curso
from inscripciones.inscripcion import Inscripcion
from calificaciones.calificacion import Calificacion
from main import menu_calificaciones


class TestCRUDCalificaciones(BasePruebasAPI):
    def setUp(self):
        super().setUp()
        a = Aprendiz("Ana", 123456, 20, "3001234567", "ana@example.com", "Calle 1")
        c = Curso("C1", "Python", "Curso", 40, "titulada")
        self.sistema.registrar_aprendiz(a)
        self.sistema.registrar_curso(c)
        self.i = Inscripcion("I1", a, c)
        self.sistema.registrar_inscripcion(self.i)
        for numero, nota in enumerate([3.0, 4.0, 5.0], 1):
            self.sistema.registrar_calificacion(Calificacion(f"N{numero}", self.i, nota))

    def test_eliminar(self):
        self.verificar_respuesta(self.solicitar("DELETE", "/calificaciones/N1"), 200)
        self.assertIsNone(self.sistema.buscar_calificacion("N1"))
        self.assertIsNotNone(self.sistema.buscar_inscripcion("I1"))
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("GET", "/calificaciones/N1")

    def test_eliminar_inexistente(self):
        self.assertFalse(self.sistema.eliminar_calificacion("N9"))
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("DELETE", "/calificaciones/N9")

    def test_cancelada(self):
        self.sistema.cancelar_inscripcion("I1")
        with self.assertRaises(Conflicto):
            self.solicitar("DELETE", "/calificaciones/N1")
        self.assertIsNotNone(self.sistema.buscar_calificacion("N1"))

    def test_finalizada(self):
        self.sistema.finalizar_inscripcion("I1")
        with self.assertRaises(Conflicto):
            self.solicitar("DELETE", "/calificaciones/N1")

    def test_promedio_pendiente(self):
        self.sistema.eliminar_calificacion("N1")
        resultado = self.sistema.consultar_rendimiento_inscripcion("I1")
        self.assertIsNone(resultado["promedio"])
        self.assertEqual(resultado["estado"], "Pendiente")

    def test_recalcular_promedio(self):
        self.sistema.registrar_calificacion(Calificacion("N4", self.i, 3.0))
        self.sistema.eliminar_calificacion("N1")
        self.assertEqual(self.sistema.calcular_promedio("I1"), 4.0)

    def test_consola(self):
        with patch("builtins.input", side_effect=["9", "N1", "n", "9", "N2", "s", "0"]), patch("sys.stdout", new_callable=StringIO):
            menu_calificaciones(self.sistema)
        self.assertIsNotNone(self.sistema.buscar_calificacion("N1"))
        self.assertIsNone(self.sistema.buscar_calificacion("N2"))


class TestCRUDCalificacionesMySQL(BaseIntegracionAPI):
    def test_eliminar(self):
        self.preparar_inscripcion_api()
        codigo = self.registrar_calificacion_api(1, 4.0)
        ruta = f"/calificaciones/{codigo}"
        self.verificar_http(self.solicitar_http("DELETE", ruta), 200)
        self.verificar_http(self.solicitar_http("GET", ruta), 404, False)
        self.verificar_http(self.solicitar_http("DELETE", ruta), 404, False)

    def test_cancelada(self):
        self.preparar_inscripcion_api()
        codigo = self.registrar_calificacion_api(1, 4.0)
        self.verificar_http(self.solicitar_http("PATCH", f"/inscripciones/{self.codigo_inscripcion}/estado", {"estado": "Cancelada"}), 200)
        self.verificar_http(self.solicitar_http("DELETE", f"/calificaciones/{codigo}"), 409, False)

    def test_finalizada(self):
        self.preparar_calificaciones_api()
        self.verificar_http(self.solicitar_http("PATCH", f"/inscripciones/{self.codigo_inscripcion}/estado", {"estado": "Finalizada"}), 200)
        self.verificar_http(self.solicitar_http("DELETE", f"/calificaciones/{self.notas_creadas[0]}"), 409, False)

    def test_recalcular_promedio(self):
        self.preparar_calificaciones_api()
        codigo = self.registrar_calificacion_api(4, 3.0)
        self.verificar_http(self.solicitar_http("DELETE", f"/calificaciones/{codigo}"), 200)
        self.assertEqual(self.sistema.calcular_promedio(self.codigo_inscripcion), 4.0)
