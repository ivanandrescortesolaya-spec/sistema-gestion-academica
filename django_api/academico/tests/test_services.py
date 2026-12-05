from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

from django.test import SimpleTestCase

from academico.services import rendimiento


class RendimientoTests(SimpleTestCase):
    def test_promedio_decimal_al_medio_y_estado(self):
        casos = (
            ([], None, "Pendiente"),
            (["5.00", "5.00"], None, "Pendiente"),
            (["2.99", "3.00", "2.99", "3.00"], Decimal("3.00"), "Aprobado"),
            (["2.99", "2.99", "2.99"], Decimal("2.99"), "Reprobado"),
        )
        for notas, promedio, estado in casos:
            with self.subTest(notas=notas):
                inscripcion = SimpleNamespace(
                    codigo="A",
                    aprendiz=SimpleNamespace(persona=SimpleNamespace(nombre="Ana")),
                    curso=SimpleNamespace(nombre="Python"),
                    calificaciones=Mock(),
                )
                inscripcion.calificaciones.all.return_value = [
                    SimpleNamespace(pk=pk, nota=Decimal(nota)) for pk, nota in enumerate(notas)
                ]
                datos = rendimiento(inscripcion)
                self.assertEqual((datos["promedio"], datos["estado"]), (promedio, estado))
