import unittest
from io import StringIO
from unittest.mock import patch
from api.excepciones import Conflicto, DatosInvalidos, RecursoNoEncontrado
from tests.api_rest import BasePruebasAPI
from tests.integracion.test_api_mysql import BaseIntegracionAPI
from main import menu_aprendices
from personas.aprendices import Aprendiz
from personas.profesores import Profesor
from cursos.curso import Curso
from inscripciones.inscripcion import Inscripcion


class TestCRUDAprendices(BasePruebasAPI):
    def setUp(self):
        super().setUp()
        self.a = Aprendiz("Ana", 123456, 20, "3001234567", "ana@example.com", "Calle 1")
        self.nuevo = Aprendiz("Ana Nueva", 123456, 21, "3001234568", "nueva@example.com", "Calle 2")
        self.datos = {"nombre": self.nuevo.nombre, "edad": self.nuevo.edad, "telefono": self.nuevo.telefono, "correo": self.nuevo.correo, "direccion": self.nuevo.direccion}
        self.ruta = "/aprendices/123456"
        self.sistema.registrar_aprendiz(self.a)

    def test_actualizar_conserva_instancia(self):
        self.assertTrue(self.sistema.actualizar_aprendiz(self.nuevo))
        self.assertIs(self.sistema.buscar_aprendiz(123456), self.a)
        self.assertEqual(self.a.correo, self.nuevo.correo)

    def test_actualizar_rol_compartido(self):
        profesor = Profesor("Ana", 123456, 20, "Ingeniera", 101, "Python")
        self.sistema.registrar_profesor(profesor)
        self.sistema.actualizar_aprendiz(self.nuevo)
        self.assertEqual(profesor.nombre, self.nuevo.nombre)
        self.assertEqual(profesor.edad, 21)
        self.assertTrue(self.sistema.eliminar_aprendiz(123456))
        self.assertIs(self.sistema.buscar_profesor(123456), profesor)

    def test_put(self):
        self.verificar_respuesta(self.solicitar("PUT", self.ruta, self.datos), 200)
        self.assertEqual(self.solicitar("GET", self.ruta).contenido["datos"]["correo"], self.nuevo.correo)

    def test_put_invalido(self):
        with self.assertRaises(DatosInvalidos):
            self.solicitar("PUT", self.ruta, dict(self.datos, correo="invalido"))
        self.assertEqual(self.a.correo, "ana@example.com")

    def test_put_documento_inmutable(self):
        with self.assertRaises(DatosInvalidos):
            self.solicitar("PUT", self.ruta, dict(self.datos, documento=999))

    def test_put_inexistente(self):
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("PUT", "/aprendices/999", self.datos)

    def test_delete(self):
        self.verificar_respuesta(self.solicitar("DELETE", self.ruta), 200)
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("GET", self.ruta)
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("DELETE", self.ruta)

    def test_delete_con_inscripcion(self):
        curso = Curso("C1", "Python", "Curso", 40, "titulada")
        self.sistema.registrar_curso(curso)
        self.sistema.registrar_inscripcion(Inscripcion("I1", self.a, curso))
        with self.assertRaises(Conflicto):
            self.solicitar("DELETE", self.ruta)
        self.assertIsNotNone(self.sistema.buscar_aprendiz(123456))

    def test_consola_actualizar(self):
        with patch("builtins.input", side_effect=["5", "123456", "Ana Nueva", "21", "3001234568", "nueva@example.com", "Calle 2", "0"]), patch("sys.stdout", new_callable=StringIO):
            menu_aprendices(self.sistema)
        self.assertEqual(self.a.nombre, "Ana Nueva")

    def test_consola_eliminar(self):
        with patch("builtins.input", side_effect=["6", "123456", "n", "6", "123456", "s", "0"]), patch("sys.stdout", new_callable=StringIO):
            menu_aprendices(self.sistema)
        self.assertIsNone(self.sistema.buscar_aprendiz(123456))


class TestCRUDAprendicesMySQL(BaseIntegracionAPI):
    def test_actualizar_y_eliminar(self):
        self.registrar_aprendiz_api()
        ruta = f"/aprendices/{self.doc_aprendiz}"
        datos = dict(self.datos_aprendiz)
        del datos["documento"]
        datos["nombre"] = "Aprendiz actualizado"
        self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        actual = self.verificar_http(self.solicitar_http("GET", ruta), 200)
        self.assertEqual(actual["nombre"], datos["nombre"])
        self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        self.verificar_http(self.solicitar_http("DELETE", ruta), 200)
        self.verificar_http(self.solicitar_http("GET", ruta), 404, False)
        self.verificar_http(self.solicitar_http("DELETE", ruta), 404, False)

    def test_eliminar_con_inscripcion(self):
        self.preparar_inscripcion_api()
        self.verificar_http(self.solicitar_http("DELETE", f"/aprendices/{self.doc_aprendiz}"), 409, False)

    def test_actualizar_con_inscripcion(self):
        self.preparar_inscripcion_api()
        datos = dict(self.datos_aprendiz)
        del datos["documento"]
        datos["nombre"] = "Aprendiz actualizado"
        self.verificar_http(self.solicitar_http("PUT", f"/aprendices/{self.doc_aprendiz}", datos), 200)
        inscripcion = self.verificar_http(self.solicitar_http("GET", f"/inscripciones/{self.codigo_inscripcion}"), 200)
        self.assertEqual(inscripcion["aprendiz"]["nombre"], datos["nombre"])
