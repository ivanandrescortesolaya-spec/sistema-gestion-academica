import unittest

from personas.profesores import Profesor
from personas.gestion_profesores import Gestion_profesores
from cursos.curso import Curso


class TestCRUDProfesores(unittest.TestCase):

    def setUp(self):

        self.gestion = Gestion_profesores()

        self.profesor = Profesor(
            "Carlos Pérez",
            123456,
            35,
            "Ingeniero",
            101,
            "Programación"
        )

        self.gestion.registrar(self.profesor)

    def crear_profesor_actualizado(self):

        return Profesor(
            "Carlos Pérez López",
            123456,
            36,
            "Ingeniero de sistemas",
            105,
            "Bases de datos"
        )

    def test_actualizar_profesor(self):

        actualizado = self.crear_profesor_actualizado()

        self.assertTrue(
            self.gestion.actualizar(actualizado)
        )

        resultado = self.gestion.buscar_por_documento(
            123456
        )

        assert resultado is not None

        self.assertEqual(
            resultado.nombre,
            "Carlos Pérez López"
        )

        self.assertEqual(resultado.edad, 36)

        self.assertEqual(
            resultado.profesion,
            "Ingeniero de sistemas"
        )

        self.assertEqual(resultado.codigo, 105)

        self.assertEqual(
            resultado.especialidad,
            "Bases de datos"
        )

    def test_actualizar_conserva_documento(self):

        self.gestion.actualizar(
            self.crear_profesor_actualizado()
        )

        self.assertEqual(
            self.profesor.documento,
            123456
        )

    def test_actualizar_conserva_instancia(self):

        self.gestion.actualizar(
            self.crear_profesor_actualizado()
        )

        resultado = self.gestion.buscar_por_documento(
            123456
        )

        self.assertIs(resultado, self.profesor)

    def test_actualizar_profesor_asignado_curso(self):

        curso = Curso(
            "CUR-001",
            "Python",
            "Curso de programación",
            48,
            "complementaria"
        )

        curso.asignar_profesor(self.profesor)

        self.gestion.actualizar(
            self.crear_profesor_actualizado()
        )

        assert curso.profesor is not None

        self.assertEqual(
            curso.profesor.nombre,
            "Carlos Pérez López"
        )

        self.assertEqual(
            curso.profesor.especialidad,
            "Bases de datos"
        )

    def test_actualizar_profesor_inexistente(self):

        profesor = Profesor(
            "Ana López",
            999999,
            30,
            "Ingeniera",
            102,
            "Python"
        )

        self.assertFalse(
            self.gestion.actualizar(profesor)
        )

    def test_actualizar_codigo_duplicado(self):

        otro = Profesor(
            "Ana López",
            654321,
            30,
            "Ingeniera",
            102,
            "Python"
        )

        self.gestion.registrar(otro)

        actualizado = Profesor(
            "Carlos Modificado",
            123456,
            40,
            "Ingeniero",
            102,
            "Java"
        )

        with self.assertRaises(ValueError):

            self.gestion.actualizar(actualizado)

        self.assertEqual(self.profesor.codigo, 101)
        self.assertEqual(self.profesor.nombre, "Carlos Pérez")
        self.assertEqual(self.profesor.edad, 35)

    def test_registrar_codigo_duplicado(self):

        otro = Profesor(
            "Ana López",
            654321,
            30,
            "Ingeniera",
            101,
            "Python"
        )

        with self.assertRaises(ValueError):

            self.gestion.registrar(otro)

        self.assertEqual(
            len(self.gestion.listar()),
            1
        )

    def test_buscar_por_codigo(self):

        resultado = self.gestion.buscar_por_codigo(
            101
        )

        self.assertIs(resultado, self.profesor)

    def test_buscar_codigo_inexistente(self):

        self.assertIsNone(
            self.gestion.buscar_por_codigo(999)
        )

    def test_eliminar_profesor(self):

        self.assertTrue(
            self.gestion.eliminar(123456)
        )

        self.assertIsNone(
            self.gestion.buscar_por_documento(123456)
        )

        self.assertEqual(
            len(self.gestion.listar()),
            0
        )

    def test_eliminar_profesor_inexistente(self):

        self.assertFalse(
            self.gestion.eliminar(999999)
        )

    def test_eliminar_profesor_dos_veces(self):

        self.assertTrue(
            self.gestion.eliminar(123456)
        )

        self.assertFalse(
            self.gestion.eliminar(123456)
        )

    def test_registrar_despues_de_eliminar(self):

        self.gestion.eliminar(123456)

        self.assertTrue(
            self.gestion.registrar(self.profesor)
        )

        self.assertEqual(
            len(self.gestion.listar()),
            1
        )


if __name__ == "__main__":
    unittest.main()