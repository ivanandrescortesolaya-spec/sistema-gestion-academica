import unittest

from gestion_academica import GestionAcademica

from personas.profesores import Profesor
from personas.aprendices import Aprendiz
from personas.gestion_profesores import Gestion_profesores
from personas.gestion_aprendices import Gestion_aprendices

from cursos.curso import Curso
from cursos.gestion_cursos import GestionCursos

from inscripciones.gestion_inscripciones import GestionInscripciones
from calificaciones.gestion_calificaciones import GestionCalificaciones

from tests.test_gestion_academica import GestionProfesoresAlternativa


class TestCRUDGestionProfesores(unittest.TestCase):

    def crear_sistema(self, profesores=None):

        return GestionAcademica(
            profesores=(
                profesores if profesores is not None
                else Gestion_profesores()
            ),
            aprendices=Gestion_aprendices(),
            cursos=GestionCursos(),
            inscripciones=GestionInscripciones(),
            calificaciones=GestionCalificaciones()
        )

    def setUp(self):

        self.sistema = self.crear_sistema()

        self.profesor = Profesor(
            "Carlos Pérez",
            123456,
            35,
            "Ingeniero",
            101,
            "Programación"
        )

        self.profesor_actualizado = Profesor(
            "Carlos Actualizado",
            123456,
            36,
            "Ingeniero de sistemas",
            102,
            "Bases de datos"
        )

        self.curso = Curso(
            "CUR001",
            "Python",
            "Fundamentos de programación",
            120,
            "titulada"
        )

    def test_buscar_profesor_por_codigo(self):

        self.sistema.registrar_profesor(self.profesor)

        self.assertIs(
            self.sistema.buscar_profesor_por_codigo(101),
            self.profesor
        )

    def test_buscar_codigo_inexistente(self):

        self.assertIsNone(
            self.sistema.buscar_profesor_por_codigo(999)
        )

    def test_actualizar_profesor(self):

        self.sistema.registrar_profesor(self.profesor)

        self.assertTrue(
            self.sistema.actualizar_profesor(
                self.profesor_actualizado
            )
        )

        resultado = self.sistema.buscar_profesor(123456)

        assert resultado is not None

        self.assertEqual(
            resultado.nombre,
            "Carlos Actualizado"
        )

        self.assertEqual(resultado.documento, 123456)
        self.assertEqual(resultado.edad, 36)
        self.assertEqual(resultado.codigo, 102)

        self.assertEqual(
            resultado.profesion,
            "Ingeniero de sistemas"
        )

        self.assertEqual(
            resultado.especialidad,
            "Bases de datos"
        )

        self.assertIsNone(
            self.sistema.buscar_profesor_por_codigo(101)
        )

        self.assertIs(
            self.sistema.buscar_profesor_por_codigo(102),
            resultado
        )

    def test_actualizar_profesor_inexistente(self):

        self.assertFalse(
            self.sistema.actualizar_profesor(
                self.profesor_actualizado
            )
        )

    def test_actualizar_codigo_duplicado(self):

        otro_profesor = Profesor(
            "Pedro Gómez",
            654321,
            40,
            "Ingeniero",
            102,
            "Redes"
        )

        self.sistema.registrar_profesor(self.profesor)
        self.sistema.registrar_profesor(otro_profesor)

        with self.assertRaises(ValueError):

            self.sistema.actualizar_profesor(
                self.profesor_actualizado
            )

        self.assertEqual(self.profesor.codigo, 101)
        self.assertEqual(self.profesor.nombre, "Carlos Pérez")

    def test_actualizar_conserva_relacion_curso(self):

        self.sistema.registrar_profesor(self.profesor)
        self.sistema.registrar_curso(self.curso)

        self.sistema.asignar_profesor(
            "CUR001",
            123456
        )

        self.assertTrue(
            self.sistema.actualizar_profesor(
                self.profesor_actualizado
            )
        )

        profesor_curso = self.curso.profesor

        assert profesor_curso is not None

        self.assertIs(
            profesor_curso,
            self.profesor
        )

        self.assertEqual(
            profesor_curso.nombre,
            "Carlos Actualizado"
        )

        self.assertEqual(profesor_curso.codigo, 102)

    def test_actualizar_datos_compartidos_aprendiz(self):

        aprendiz = Aprendiz(
            "Carlos Pérez",
            123456,
            35,
            "3001234567",
            "carlos@gmail.com",
            "Calle 10"
        )

        self.sistema.registrar_profesor(self.profesor)
        self.sistema.registrar_aprendiz(aprendiz)

        self.assertTrue(
            self.sistema.actualizar_profesor(
                self.profesor_actualizado
            )
        )

        resultado = self.sistema.buscar_aprendiz(123456)

        assert resultado is not None

        self.assertEqual(
            resultado.nombre,
            "Carlos Actualizado"
        )

        self.assertEqual(resultado.edad, 36)

        self.assertEqual(
            resultado.correo,
            "carlos@gmail.com"
        )

    def test_eliminar_profesor(self):

        self.sistema.registrar_profesor(self.profesor)

        self.assertTrue(
            self.sistema.eliminar_profesor(123456)
        )

        self.assertIsNone(
            self.sistema.buscar_profesor(123456)
        )

        self.assertIsNone(
            self.sistema.buscar_profesor_por_codigo(101)
        )

        self.assertEqual(
            self.sistema.listar_profesores(),
            []
        )

    def test_eliminar_profesor_inexistente(self):

        self.assertFalse(
            self.sistema.eliminar_profesor(999999)
        )

    def test_eliminar_profesor_con_curso(self):

        self.sistema.registrar_profesor(self.profesor)
        self.sistema.registrar_curso(self.curso)

        self.sistema.asignar_profesor(
            "CUR001",
            123456
        )

        with self.assertRaises(ValueError):

            self.sistema.eliminar_profesor(123456)

        self.assertIs(
            self.sistema.buscar_profesor(123456),
            self.profesor
        )

        self.assertIs(
            self.curso.profesor,
            self.profesor
        )

    def test_eliminar_conserva_rol_aprendiz(self):

        aprendiz = Aprendiz(
            "Carlos Pérez",
            123456,
            35,
            "3001234567",
            "carlos@gmail.com",
            "Calle 10"
        )

        self.sistema.registrar_profesor(self.profesor)
        self.sistema.registrar_aprendiz(aprendiz)

        self.assertTrue(
            self.sistema.eliminar_profesor(123456)
        )

        self.assertIsNone(
            self.sistema.buscar_profesor(123456)
        )

        self.assertIs(
            self.sistema.buscar_aprendiz(123456),
            aprendiz
        )

    def test_resumen_despues_de_eliminar(self):

        self.sistema.registrar_profesor(self.profesor)

        self.assertEqual(
            self.sistema.obtener_resumen()["profesores"],
            1
        )

        self.assertTrue(
            self.sistema.eliminar_profesor(123456)
        )

        self.assertEqual(
            self.sistema.obtener_resumen()["profesores"],
            0
        )

    def test_crud_implementacion_alternativa(self):

        sistema = self.crear_sistema(
            profesores=GestionProfesoresAlternativa()
        )

        self.assertTrue(
            sistema.registrar_profesor(self.profesor)
        )

        self.assertIs(
            sistema.buscar_profesor_por_codigo(101),
            self.profesor
        )

        self.assertTrue(
            sistema.actualizar_profesor(
                self.profesor_actualizado
            )
        )

        resultado = sistema.buscar_profesor(123456)

        assert resultado is not None

        self.assertEqual(resultado.codigo, 102)

        self.assertEqual(
            resultado.nombre,
            "Carlos Actualizado"
        )

        self.assertTrue(
            sistema.eliminar_profesor(123456)
        )

        self.assertIsNone(
            sistema.buscar_profesor(123456)
        )

        self.assertEqual(
            sistema.listar_profesores(),
            []
        )


if __name__ == "__main__":
    unittest.main()