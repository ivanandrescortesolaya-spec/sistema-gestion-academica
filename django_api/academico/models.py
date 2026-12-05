from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone

DOCUMENTO = r"^[1-9][0-9]{0,19}\Z"
CODIGO = r"^[A-Za-z0-9_-]{1,30}\Z"
TELEFONO = r"^\+?[0-9]{1,20}\Z"
COLLATION_BIN = "utf8mb4_0900_bin"


def texto_obligatorio(*campos):
    return [
        models.CheckConstraint(
            condition=models.Q(**{f"{campo}__regex": r"[^[:space:]]"}),
            name=f"%(class)s_{campo}_no_vacio",
        )
        for campo in campos
    ]


class Persona(models.Model):
    documento = models.CharField(max_length=20, unique=True, validators=[RegexValidator(DOCUMENTO)])
    nombre = models.CharField(max_length=150)
    edad = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(documento__regex=r"^[1-9][0-9]{0,19}$"),
                name="persona_documento_positivo",
            ),
            *texto_obligatorio("nombre"),
        ]


class Profesor(models.Model):
    persona = models.OneToOneField(Persona, primary_key=True, on_delete=models.PROTECT)
    codigo = models.PositiveIntegerField(unique=True, validators=[MinValueValidator(1)])
    profesion = models.CharField(max_length=100)
    especialidad = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(codigo__gt=0), name="profesor_codigo_positivo"),
            *texto_obligatorio("profesion", "especialidad"),
        ]


class Aprendiz(models.Model):
    persona = models.OneToOneField(Persona, primary_key=True, on_delete=models.PROTECT)
    telefono = models.CharField(max_length=20, validators=[RegexValidator(TELEFONO)])
    correo = models.EmailField(max_length=254)
    direccion = models.CharField(max_length=200)

    class Meta:
        constraints = texto_obligatorio("telefono", "correo", "direccion")


class Modalidad(models.Model):
    nombre = models.CharField(max_length=50, unique=True, db_collation="utf8mb4_0900_ai_ci")
    descripcion = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        constraints = texto_obligatorio("nombre")


class ConCodigo(models.Model):
    codigo = models.CharField(
        max_length=30, unique=True, db_collation=COLLATION_BIN, validators=[RegexValidator(CODIGO)]
    )

    class Meta:
        abstract = True
        constraints = [
            models.CheckConstraint(
                condition=models.Q(codigo__regex=r"^[A-Za-z0-9_-]{1,30}$"),
                name="%(class)s_codigo_valido",
            )
        ]


class Curso(ConCodigo):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=16000)
    duracion_horas = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    modalidad = models.ForeignKey(Modalidad, on_delete=models.PROTECT, related_name="cursos")
    profesor = models.ForeignKey(
        Profesor, on_delete=models.PROTECT, related_name="cursos", null=True, blank=True
    )

    class Meta(ConCodigo.Meta):
        constraints = [
            *ConCodigo.Meta.constraints,
            models.CheckConstraint(
                condition=models.Q(duracion_horas__gt=0), name="curso_duracion_positiva"
            ),
            *texto_obligatorio("nombre", "descripcion"),
        ]


class Inscripcion(ConCodigo):
    class Estado(models.TextChoices):
        ACTIVA = "Activa"
        CANCELADA = "Cancelada"
        FINALIZADA = "Finalizada"

    aprendiz = models.ForeignKey(Aprendiz, on_delete=models.PROTECT, related_name="inscripciones")
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT, related_name="inscripciones")
    fecha_inscripcion = models.DateField(default=timezone.localdate)
    estado = models.CharField(
        max_length=15, choices=Estado.choices, default=Estado.ACTIVA, db_collation=COLLATION_BIN
    )

    class Meta(ConCodigo.Meta):
        constraints = [
            *ConCodigo.Meta.constraints,
            models.UniqueConstraint(fields=["aprendiz", "curso"], name="inscripcion_aprendiz_curso"),
            models.CheckConstraint(
                condition=models.Q(estado__in=["Activa", "Cancelada", "Finalizada"]),
                name="inscripcion_estado_valido",
            ),
        ]


class Calificacion(ConCodigo):
    inscripcion = models.ForeignKey(
        Inscripcion, on_delete=models.PROTECT, related_name="calificaciones"
    )
    nota = models.DecimalField(
        max_digits=3, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    fecha = models.DateField(default=timezone.localdate)

    class Meta(ConCodigo.Meta):
        constraints = [
            *ConCodigo.Meta.constraints,
            models.CheckConstraint(condition=models.Q(nota__range=(0, 5)), name="calificacion_nota_valida"),
        ]
