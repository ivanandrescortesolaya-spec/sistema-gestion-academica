from io import StringIO
from unittest.mock import patch
from api.excepciones import Conflicto, DatosInvalidos, RecursoNoEncontrado
from tests.api_rest import BasePruebasAPI
from tests.integracion.test_api_mysql import BaseIntegracionAPI
from cursos.curso import Curso
from personas.profesores import Profesor
from personas.aprendices import Aprendiz
from inscripciones.inscripcion import Inscripcion
from main import menu_cursos


class TestCRUDCursos(BasePruebasAPI):
    def setUp(self):
        super().setUp()
        self.curso = Curso("C1", "Python", "Inicial", 40, "titulada")
        self.sistema.registrar_curso(self.curso)
        self.ruta = "/cursos/C1"
        self.datos = {"nombre": "Python avanzado", "descripcion": "Actualizado", "duracion_horas": 80, "modalidad": "complementaria"}

    def test_actualizar(self):
        self.verificar_respuesta(self.solicitar("PUT", self.ruta, self.datos), 200)
        self.assertIs(self.sistema.buscar_curso("C1"), self.curso)
        self.assertEqual(self.curso.nombre, self.datos["nombre"])
        self.assertEqual(self.curso.modalidad, "complementaria")

    def test_conserva_profesor(self):
        profesor = Profesor("Ana", 123, 30, "Ingeniera", 101, "Python")
        self.sistema.registrar_profesor(profesor)
        self.sistema.asignar_profesor("C1", 123)
        self.solicitar("PUT", self.ruta, self.datos)
        self.assertIs(self.curso.profesor, profesor)

    def test_invalido(self):
        for datos in (dict(self.datos, duracion_horas=0), dict(self.datos, modalidad="otra"), dict(self.datos, codigo="C2")):
            with self.subTest(datos=datos), self.assertRaises(DatosInvalidos):
                self.solicitar("PUT", self.ruta, datos)
        self.assertEqual(self.curso.nombre, "Python")

    def test_actualizar_inexistente(self):
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("PUT", "/cursos/C2", self.datos)

    def test_eliminar(self):
        self.verificar_respuesta(self.solicitar("DELETE", self.ruta), 200)
        with self.assertRaises(RecursoNoEncontrado):
            self.solicitar("DELETE", self.ruta)

    def test_inscripcion(self):
        aprendiz = Aprendiz("Ana", 123, 20, "3001234567", "ana@example.com", "Calle 1")
        self.sistema.registrar_aprendiz(aprendiz)
        inscripcion = Inscripcion("I1", aprendiz, self.curso)
        self.sistema.registrar_inscripcion(inscripcion)
        self.solicitar("PUT", self.ruta, self.datos)
        self.assertEqual(inscripcion.curso.nombre, self.datos["nombre"])
        with self.assertRaises(Conflicto):
            self.solicitar("DELETE", self.ruta)

    def test_consola_actualizar(self):
        with patch("builtins.input", side_effect=["6", "C1", "Nuevo", "Descripción", "80", "complementaria", "0"]), patch("sys.stdout", new_callable=StringIO):
            menu_cursos(self.sistema)
        self.assertEqual(self.curso.nombre, "Nuevo")

    def test_consola_eliminar(self):
        with patch("builtins.input", side_effect=["7", "C1", "n", "7", "C1", "s", "0"]), patch("sys.stdout", new_callable=StringIO):
            menu_cursos(self.sistema)
        self.assertIsNone(self.sistema.buscar_curso("C1"))


class TestCRUDCursosMySQL(BaseIntegracionAPI):
    def test_actualizar_eliminar(self):
        self.registrar_curso_api()
        ruta = f"/cursos/{self.codigo_curso}"
        datos = dict(self.datos_curso)
        del datos["codigo"]
        datos.update(nombre="Curso actualizado", modalidad="titulada", duracion_horas=80)
        self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        actual = self.verificar_http(self.solicitar_http("GET", ruta), 200)
        self.assertEqual(actual["nombre"], datos["nombre"])
        self.assertEqual(actual["modalidad"], datos["modalidad"])
        self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        self.verificar_http(self.solicitar_http("DELETE", ruta), 200)
        self.verificar_http(self.solicitar_http("GET", ruta), 404, False)

    def test_inscripcion(self):
        self.preparar_inscripcion_api()
        ruta = f"/cursos/{self.codigo_curso}"
        datos = dict(self.datos_curso)
        del datos["codigo"]
        datos["nombre"] = "Curso actualizado"
        self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        inscripcion = self.verificar_http(self.solicitar_http("GET", f"/inscripciones/{self.codigo_inscripcion}"), 200)
        self.assertEqual(inscripcion["curso"]["nombre"], datos["nombre"])
        self.verificar_http(self.solicitar_http("DELETE", ruta), 409, False)

    def test_conserva_profesor(self):
        self.registrar_profesor_api()
        self.registrar_curso_api()
        ruta = f"/cursos/{self.codigo_curso}"
        self.verificar_http(self.solicitar_http("PUT", ruta + "/profesor", {"documento": self.doc_profesor}), 200)
        datos = dict(self.datos_curso)
        del datos["codigo"]
        datos["nombre"] = "Curso actualizado"
        actual = self.verificar_http(self.solicitar_http("PUT", ruta, datos), 200)
        self.assertEqual(int(actual["profesor"]["documento"]), self.doc_profesor)
