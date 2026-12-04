
import unittest

from io import StringIO
from unittest.mock import patch

from gestion_academica import GestionAcademica

from personas.profesores import Profesor
from personas.gestion_profesores import Gestion_profesores
from personas.gestion_aprendices import Gestion_aprendices

from cursos.curso import Curso
from cursos.gestion_cursos import GestionCursos

from inscripciones.gestion_inscripciones import (
    GestionInscripciones
)

from calificaciones.gestion_calificaciones import (
    GestionCalificaciones
)

from main import menu_profesores


class TestCRUDMainProfesores(unittest.TestCase):

    def setUp(self):

        self.sistema = GestionAcademica(
            profesores=Gestion_profesores(),
            aprendices=Gestion_aprendices(),
            cursos=GestionCursos(),
            inscripciones=GestionInscripciones(),
            calificaciones=GestionCalificaciones()
        )

        self.profesor = Profesor(
            "Carlos Pérez",
            123456,
            35,
            "Ingeniero",
            101,
            "Programación"
        )

        self.curso = Curso(
            "CUR001",
            "Python",
            "Fundamentos de programación",
            120,
            "titulada"
        )

        self.datos_actualizacion = [
            "6",
            "123456",
            "Carlos Actualizado",
            "40",
            "Ingeniero de sistemas",
            "102",
            "Bases de datos",
            "0"
        ]

    # Funciones auxiliares

    def ejecutar_menu(self, datos):

        with patch(
            "builtins.input",
            side_effect=datos
        ):

            with patch(
                "sys.stdout",
                new_callable=StringIO
            ) as salida:

                menu_profesores(self.sistema)

        return salida.getvalue()

    def preparar_profesor(self):

        self.assertTrue(
            self.sistema.registrar_profesor(
                self.profesor
            )
        )

    def preparar_curso_asignado(self):

        self.preparar_profesor()

        self.assertTrue(
            self.sistema.registrar_curso(
                self.curso
            )
        )

        self.assertTrue(
            self.sistema.asignar_profesor(
                self.curso.codigo,
                self.profesor.documento
            )
        )

    # Actualizacion de profesores

    def test_actualizar_profesor(self):

        self.preparar_profesor()

        resultado = self.ejecutar_menu(
            self.datos_actualizacion
        )

        profesor = self.sistema.buscar_profesor(
            123456
        )

        self.assertIsNotNone(profesor)
        assert profesor is not None

        self.assertEqual(
            profesor.nombre,
            "Carlos Actualizado"
        )

        self.assertEqual(profesor.documento, 123456)
        self.assertEqual(profesor.edad, 40)

        self.assertEqual(
            profesor.profesion,
            "Ingeniero de sistemas"
        )

        self.assertEqual(profesor.codigo, 102)

        self.assertEqual(
            profesor.especialidad,
            "Bases de datos"
        )

        self.assertIn(
            "Profesor actualizado correctamente",
            resultado
        )

    def test_actualizar_profesor_inexistente(self):

        resultado = self.ejecutar_menu(
            ["6", "999999", "0"]
        )

        self.assertIn(
            "Profesor no encontrado",
            resultado
        )

        self.assertEqual(
            self.sistema.listar_profesores(),
            []
        )

    def test_actualizar_documento_invalido(self):

        resultado = self.ejecutar_menu(
            ["6", "ABC", "0"]
        )

        self.assertIn(
            "Error:",
            resultado
        )

    def test_actualizar_datos_invalidos(self):

        self.preparar_profesor()

        resultado = self.ejecutar_menu([
            "6",
            "123456",
            "Nombre modificado",
            "-1",
            "Ingeniero",
            "102",
            "Python",
            "0"
        ])

        self.assertIn("Error:", resultado)

        profesor = self.sistema.buscar_profesor(
            123456
        )

        assert profesor is not None

        self.assertEqual(
            profesor.nombre,
            "Carlos Pérez"
        )

        self.assertEqual(profesor.edad, 35)
        self.assertEqual(profesor.codigo, 101)

    def test_actualizar_codigo_duplicado(self):

        self.preparar_profesor()

        segundo = Profesor(
            "Segundo profesor",
            987654,
            30,
            "Ingeniero",
            102,
            "Python"
        )

        self.assertTrue(
            self.sistema.registrar_profesor(
                segundo
            )
        )

        resultado = self.ejecutar_menu(
            self.datos_actualizacion
        )

        self.assertIn("Error:", resultado)

        profesor = self.sistema.buscar_profesor(
            123456
        )

        assert profesor is not None

        self.assertEqual(
            profesor.nombre,
            "Carlos Pérez"
        )

        self.assertEqual(profesor.codigo, 101)

        self.assertEqual(
            len(self.sistema.listar_profesores()),
            2
        )

    def test_actualizar_conserva_curso(self):

        self.preparar_curso_asignado()

        resultado = self.ejecutar_menu(
            self.datos_actualizacion
        )

        self.assertIn(
            "Profesor actualizado correctamente",
            resultado
        )

        curso = self.sistema.buscar_curso(
            "CUR001"
        )

        assert curso is not None
        assert curso.profesor is not None

        self.assertEqual(
            curso.profesor.documento,
            123456
        )

        self.assertEqual(
            curso.profesor.nombre,
            "Carlos Actualizado"
        )

        self.assertEqual(
            curso.profesor.codigo,
            102
        )

        self.assertIs(
            curso.profesor,
            self.profesor
        )

    # Eliminacion de profesores

    def test_eliminar_profesor(self):

        self.preparar_profesor()

        resultado = self.ejecutar_menu(
            ["7", "123456", "s", "0"]
        )

        self.assertIn(
            "Profesor eliminado correctamente",
            resultado
        )

        self.assertIsNone(
            self.sistema.buscar_profesor(
                123456
            )
        )

        self.assertEqual(
            self.sistema.listar_profesores(),
            []
        )

    def test_cancelar_eliminacion(self):

        self.preparar_profesor()

        resultado = self.ejecutar_menu(
            ["7", "123456", "n", "0"]
        )

        self.assertIn(
            "Eliminación cancelada",
            resultado
        )

        self.assertIs(
            self.sistema.buscar_profesor(
                123456
            ),
            self.profesor
        )

    def test_eliminar_profesor_inexistente(self):

        resultado = self.ejecutar_menu(
            ["7", "999999", "0"]
        )

        self.assertIn(
            "Profesor no encontrado",
            resultado
        )

    def test_eliminar_profesor_con_curso(self):

        self.preparar_curso_asignado()

        resultado = self.ejecutar_menu(
            ["7", "123456", "s", "0"]
        )

        self.assertIn(
            "No se puede eliminar un profesor "
            "con cursos asignados",
            resultado
        )

        self.assertIs(
            self.sistema.buscar_profesor(
                123456
            ),
            self.profesor
        )

        self.assertIs(
            self.curso.profesor,
            self.profesor
        )

    # Busqueda por codigo

    def test_buscar_profesor_por_codigo(self):

        self.preparar_profesor()

        resultado = self.ejecutar_menu(
            ["8", "101", "0"]
        )

        self.assertIn(
            "Carlos Pérez",
            resultado
        )

        self.assertIn(
            "123456",
            resultado
        )

        self.assertIn(
            "Programación",
            resultado
        )

    def test_buscar_codigo_inexistente(self):

        self.preparar_profesor()

        resultado = self.ejecutar_menu(
            ["8", "999", "0"]
        )

        self.assertIn(
            "Profesor no encontrado",
            resultado
        )

    def test_buscar_codigo_invalido(self):

        for codigo in ("ABC", "0", "-1"):

            with self.subTest(codigo=codigo):

                resultado = self.ejecutar_menu(
                    ["8", codigo, "0"]
                )

                self.assertIn(
                    "Error:",
                    resultado
                )


if __name__ == "__main__":

    unittest.main()
