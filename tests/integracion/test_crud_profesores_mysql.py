from tests.integracion import BaseIntegracion

from personas.profesores import Profesor
from personas.aprendices import Aprendiz

from persistencia.repositorios.repositorio_profesores import (
    RepositorioProfesores
)

from persistencia.repositorios.repositorio_aprendices import (
    RepositorioAprendices
)


class TestCRUDProfesoresMySQL(BaseIntegracion):

    def setUp(self):

        super().setUp()

        self.repositorio = RepositorioProfesores(
            self.conexion
        )

        self.repositorio_aprendices = RepositorioAprendices(
            self.conexion
        )

    def profesor_actualizado(self) -> Profesor:

        return Profesor(
            nombre="Profesor actualizado",
            documento=self.profesor.documento,
            edad=40,
            profesion="Ingeniero de sistemas",
            codigo=self.profesor.codigo,
            especialidad="Bases de datos"
        )

    def test_actualizar_profesor(self):

        self.preparar_profesor()

        actualizado = self.profesor_actualizado()

        self.assertTrue(
            self.repositorio.actualizar(actualizado)
        )

        resultado = self.repositorio.buscar_por_documento(
            actualizado.documento
        )

        self.assertIsNotNone(resultado)
        assert resultado is not None

        self.assertEqual(resultado.nombre, actualizado.nombre)
        self.assertEqual(resultado.edad, actualizado.edad)
        self.assertEqual(resultado.profesion, actualizado.profesion)
        self.assertEqual(resultado.codigo, actualizado.codigo)
        self.assertEqual(
            resultado.especialidad,
            actualizado.especialidad
        )

    def test_actualizar_conserva_documento(self):

        self.preparar_profesor()

        actualizado = self.profesor_actualizado()

        self.assertTrue(
            self.repositorio.actualizar(actualizado)
        )

        resultado = self.repositorio.buscar_por_documento(
            self.profesor.documento
        )

        self.assertIsNotNone(resultado)
        assert resultado is not None

        self.assertEqual(
            resultado.documento,
            self.profesor.documento
        )

    def test_actualizar_profesor_inexistente(self):

        self.assertFalse(
            self.repositorio.actualizar(
                self.profesor_actualizado()
            )
        )

    def test_actualizar_sin_cambios(self):

        self.preparar_profesor()

        self.assertTrue(
            self.repositorio.actualizar(self.profesor)
        )

    def test_actualizar_persistencia(self):

        self.preparar_profesor()

        actualizado = self.profesor_actualizado()

        self.assertTrue(
            self.repositorio.actualizar(actualizado)
        )

        nuevo_repositorio = RepositorioProfesores(
            self.conexion
        )

        resultado = nuevo_repositorio.buscar_por_documento(
            actualizado.documento
        )

        self.assertIsNotNone(resultado)
        assert resultado is not None

        self.assertEqual(
            resultado.nombre,
            actualizado.nombre
        )

        self.assertEqual(
            resultado.especialidad,
            actualizado.especialidad
        )

    def test_eliminar_profesor(self):

        self.preparar_profesor()

        self.assertTrue(
            self.repositorio.eliminar(
                self.profesor.documento
            )
        )

        self.assertIsNone(
            self.repositorio.buscar_por_documento(
                self.profesor.documento
            )
        )

    def test_eliminar_profesor_inexistente(self):

        self.assertFalse(
            self.repositorio.eliminar(
                self.profesor.documento
            )
        )

    def test_eliminar_profesor_dos_veces(self):

        self.preparar_profesor()

        self.assertTrue(
            self.repositorio.eliminar(
                self.profesor.documento
            )
        )

        self.assertFalse(
            self.repositorio.eliminar(
                self.profesor.documento
            )
        )

    def test_eliminar_persona_sin_otro_rol(self):

        self.preparar_profesor()

        self.assertTrue(
            self.repositorio.eliminar(
                self.profesor.documento
            )
        )

        with self.conexion.transaccion() as conexion:

            cursor = conexion.cursor()

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM persona
                    WHERE documento = %s
                """, (str(self.profesor.documento),))

                self.assertEqual(
                    cursor.fetchone(),
                    (0,)
                )

            finally:

                cursor.close()

    def test_eliminar_profesor_con_curso_asignado(self):

        self.preparar_profesor()
        self.preparar_curso()

        self.assertTrue(
            self.sistema.asignar_profesor(
                self.curso.codigo,
                self.profesor.documento
            )
        )

        with self.assertRaises(ValueError):

            self.repositorio.eliminar(
                self.profesor.documento
            )

        self.assertIsNotNone(
            self.repositorio.buscar_por_documento(
                self.profesor.documento
            )
        )

        curso = self.sistema.buscar_curso(
            self.curso.codigo
        )

        self.assertIsNotNone(curso)
        assert curso is not None

        self.assertIsNotNone(curso.profesor)
        assert curso.profesor is not None

        self.assertEqual(
            curso.profesor.documento,
            self.profesor.documento
        )

    def test_actualizar_profesor_con_curso_asignado(self):

        self.preparar_profesor()
        self.preparar_curso()

        self.assertTrue(
            self.sistema.asignar_profesor(
                self.curso.codigo,
                self.profesor.documento
            )
        )

        actualizado = self.profesor_actualizado()

        self.assertTrue(
            self.repositorio.actualizar(actualizado)
        )

        curso = self.sistema.buscar_curso(
            self.curso.codigo
        )

        self.assertIsNotNone(curso)
        assert curso is not None

        self.assertIsNotNone(curso.profesor)
        assert curso.profesor is not None

        self.assertEqual(
            curso.profesor.nombre,
            actualizado.nombre
        )

    def test_eliminar_conserva_rol_aprendiz(self):

        self.preparar_profesor()

        aprendiz = Aprendiz(
            nombre=self.profesor.nombre,
            documento=self.profesor.documento,
            edad=self.profesor.edad,
            telefono="3001234567",
            correo="crud@example.com",
            direccion="Dirección de prueba"
        )

        self.assertTrue(
            self.repositorio_aprendices.registrar(aprendiz)
        )

        try:

            self.assertTrue(
                self.repositorio.eliminar(
                    self.profesor.documento
                )
            )

            self.assertIsNone(
                self.repositorio.buscar_por_documento(
                    self.profesor.documento
                )
            )

            resultado = (
                self.repositorio_aprendices.buscar_documento(
                    aprendiz.documento
                )
            )

            self.assertIsNotNone(resultado)

        finally:

            with self.conexion.transaccion() as conexion:

                cursor = conexion.cursor()

                try:

                    cursor.execute("""
                        DELETE a
                        FROM aprendiz a
                        INNER JOIN persona p
                            ON p.id_persona = a.id_persona
                        WHERE p.documento = %s
                    """, (str(aprendiz.documento),))

                    cursor.execute("""
                        DELETE p
                        FROM persona p
                        LEFT JOIN profesor pr
                            ON pr.id_persona = p.id_persona
                        WHERE p.documento = %s
                          AND pr.id_persona IS NULL
                    """, (str(aprendiz.documento),))

                finally:

                    cursor.close()

    def test_actualizar_codigo_duplicado_rollback(self):

        self.preparar_profesor()

        segundo = Profesor(
            nombre="Segundo profesor",
            documento=self.aprendiz.documento,
            edad=30,
            profesion="Ingeniero",
            codigo=self.profesor.codigo + 1,
            especialidad="Python"
        )

        self.assertTrue(
            self.repositorio.registrar(segundo)
        )

        try:

            actualizado = Profesor(
                nombre="Nombre que no debe guardarse",
                documento=self.profesor.documento,
                edad=50,
                profesion="Nueva profesión",
                codigo=segundo.codigo,
                especialidad="Nueva especialidad"
            )

            with self.assertRaises(ValueError):

                self.repositorio.actualizar(actualizado)

            resultado = (
                self.repositorio.buscar_por_documento(
                    self.profesor.documento
                )
            )

            self.assertIsNotNone(resultado)
            assert resultado is not None

            self.assertEqual(
                resultado.nombre,
                self.profesor.nombre
            )

            self.assertEqual(
                resultado.edad,
                self.profesor.edad
            )

            self.assertEqual(
                resultado.codigo,
                self.profesor.codigo
            )

            self.assertEqual(
                resultado.profesion,
                self.profesor.profesion
            )

            self.assertEqual(
                resultado.especialidad,
                self.profesor.especialidad
            )

        finally:

            self.repositorio.eliminar(
                segundo.documento
            )

    def test_registrar_despues_de_eliminar(self):

        self.preparar_profesor()

        self.assertTrue(
            self.repositorio.eliminar(
                self.profesor.documento
            )
        )

        self.assertTrue(
            self.repositorio.registrar(
                self.profesor
            )
        )

        self.assertIsNotNone(
            self.repositorio.buscar_por_documento(
                self.profesor.documento
            )
        )