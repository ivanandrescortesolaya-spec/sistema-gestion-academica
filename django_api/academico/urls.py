from django.urls import re_path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.trailing_slash = "/?"
router.register("profesores", views.ProfesorViewSet)
router.register("aprendices", views.AprendizViewSet)
router.register("modalidades", views.ModalidadViewSet)
router.register("cursos", views.CursoViewSet)
router.register("inscripciones", views.InscripcionViewSet)
router.register("calificaciones", views.CalificacionViewSet)

urlpatterns = [
    re_path(r"^salud/?$", views.salud, name="salud"),
    re_path(r"^reportes/resumen/?$", views.resumen, name="resumen"),
    re_path(r"^reportes/calificaciones/?$", views.reporte_calificaciones, name="reporte-calificaciones"),
    *router.urls,
    re_path(r"^.*$", views.ruta_desconocida),
]
