import unittest

from tests.integracion import BaseIntegracion


class TestBusquedaProfesoresMySQL(BaseIntegracion):

    def test_buscar_profesor_por_codigo(self):

        self.preparar_profesor()

        resultado = self.sistema.buscar_profesor_por_codigo(
            self.profesor.codigo
        )

        assert resultado is not None

        self.assertEqual(
            resultado.documento,
            self.profesor.documento
        )

        self.assertEqual(
            resultado.codigo,
            self.profesor.codigo
        )

        self.assertEqual(
            resultado.nombre,
            self.profesor.nombre
        )

        self.assertEqual(
            resultado.edad,
            self.profesor.edad
        )

        self.assertEqual(
            resultado.profesion,
            self.profesor.profesion
        )

        self.assertEqual(
            resultado.especialidad,
            self.profesor.especialidad
        )

    def test_buscar_codigo_inexistente(self):

        self.assertIsNone(
            self.sistema.buscar_profesor_por_codigo(0)
        )


if __name__ == "__main__":
    unittest.main()
    