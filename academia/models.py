"""Modelos ORM que implementan físicamente el MER documentado.

Los nombres de tabla y columna se fijan explícitamente para que las migraciones
de Django produzcan el mismo esquema descrito en ``database/schema.sql``.
"""

from django.db import models

TIPO_PROFESOR = "profesor"
TIPO_APRENDIZ = "aprendiz"
ESTADO_ACTIVO = "activo"
ESTADO_RETIRADO = "retirado"
ESTADO_COMPLETADO = "completado"


class Persona(models.Model):
    TIPOS = [(TIPO_PROFESOR, "Profesor"), (TIPO_APRENDIZ, "Aprendiz")]

    id = models.AutoField(primary_key=True, db_column="id_persona")
    tipo = models.CharField(max_length=9, choices=TIPOS)
    nombre = models.CharField(max_length=150)
    documento = models.CharField(max_length=30, unique=True)
    edad = models.IntegerField()

    class Meta:
        db_table = "persona"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(tipo__in=[TIPO_PROFESOR, TIPO_APRENDIZ]),
                name="ck_persona_tipo",
            ),
            models.CheckConstraint(
                condition=models.Q(edad__gte=0) & models.Q(edad__lte=120),
                name="ck_persona_edad",
            ),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.documento})"


class Profesor(models.Model):
    id = models.OneToOneField(
        Persona,
        primary_key=True,
        on_delete=models.CASCADE,
        db_column="id_profesor",
        related_name="profesor",
    )
    codigo = models.CharField(max_length=20, unique=True)
    profesion = models.CharField(max_length=100)
    especialidad = models.CharField(max_length=100)

    class Meta:
        db_table = "profesor"

    def __str__(self):
        return f"{self.codigo} - {self.id.nombre}"


class Aprendiz(models.Model):
    id = models.OneToOneField(
        Persona,
        primary_key=True,
        on_delete=models.CASCADE,
        db_column="id_aprendiz",
        related_name="aprendiz",
    )
    telefono = models.CharField(max_length=30)
    email = models.CharField(max_length=120)
    direccion = models.CharField(max_length=200)

    class Meta:
        db_table = "aprendiz"

    def __str__(self):
        return f"{self.id.documento} - {self.id.nombre}"


class Modalidad(models.Model):
    TITULADA = "titulada"
    COMPLEMENTARIA = "complementaria"

    id = models.AutoField(primary_key=True, db_column="id_modalidad")
    nombre = models.CharField(max_length=20, unique=True)
    reglas = models.TextField(max_length=250)

    class Meta:
        db_table = "modalidad"

    def __str__(self):
        return self.nombre


class Curso(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_curso")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    duracion_horas = models.IntegerField()
    id_modalidad = models.ForeignKey(
        Modalidad, on_delete=models.PROTECT, db_column="id_modalidad"
    )
    id_profesor = models.ForeignKey(
        Profesor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="id_profesor",
    )

    class Meta:
        db_table = "curso"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duracion_horas__gt=0), name="ck_curso_duracion"
            )
        ]

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Inscripcion(models.Model):
    ACTIVO = ESTADO_ACTIVO
    RETIRADO = ESTADO_RETIRADO
    COMPLETADO = ESTADO_COMPLETADO
    ESTADOS = [
        (ESTADO_ACTIVO, "Activo"),
        (ESTADO_RETIRADO, "Retirado"),
        (ESTADO_COMPLETADO, "Completado"),
    ]

    id = models.AutoField(primary_key=True, db_column="id_inscripcion")
    id_aprendiz = models.ForeignKey(
        Aprendiz, on_delete=models.CASCADE, db_column="id_aprendiz"
    )
    id_curso = models.ForeignKey(Curso, on_delete=models.CASCADE, db_column="id_curso")
    fecha = models.DateField()
    estado = models.CharField(max_length=12, choices=ESTADOS, default=ACTIVO)

    class Meta:
        db_table = "inscripcion"
        constraints = [
            models.UniqueConstraint(
                fields=["id_aprendiz", "id_curso"], name="uq_inscripcion"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estado__in=[ESTADO_ACTIVO, ESTADO_RETIRADO, ESTADO_COMPLETADO]
                ),
                name="ck_inscripcion_estado",
            ),
        ]

    def __str__(self):
        return f"{self.id_aprendiz} -> {self.id_curso} ({self.estado})"


class Calificacion(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_calificacion")
    id_inscripcion = models.OneToOneField(
        Inscripcion, on_delete=models.CASCADE, db_column="id_inscripcion"
    )

    class Meta:
        db_table = "calificacion"

    def __str__(self):
        return f"Calificación {self.id} de {self.id_inscripcion}"


class Nota(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_nota")
    id_calificacion = models.ForeignKey(
        Calificacion, on_delete=models.CASCADE, db_column="id_calificacion"
    )
    numero = models.PositiveIntegerField()
    valor = models.FloatField()

    class Meta:
        db_table = "nota"
        constraints = [
            models.UniqueConstraint(
                fields=["id_calificacion", "numero"], name="uq_nota"
            ),
            models.CheckConstraint(
                condition=models.Q(valor__gte=0.0) & models.Q(valor__lte=5.0),
                name="ck_nota_valor",
            ),
        ]

    def __str__(self):
        return f"Nota {self.numero}: {self.valor}"
