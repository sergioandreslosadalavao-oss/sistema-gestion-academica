"""Validación de entrada y serialización JSON de la API REST.

Las clases de entrada usan DRF; la salida se construye explícitamente para no
acoplar la representación HTTP a los modelos del dominio.
"""

from rest_framework import serializers


class ProfesorInput(serializers.Serializer):
    nombre = serializers.CharField(max_length=150)
    documento = serializers.CharField(max_length=30)
    edad = serializers.IntegerField(min_value=0, max_value=120)
    profesion = serializers.CharField(max_length=100)
    codigo = serializers.CharField(max_length=20)
    especialidad = serializers.CharField(max_length=100)


class ProfesorUpdateInput(serializers.Serializer):
    nombre = serializers.CharField(max_length=150, required=False)
    edad = serializers.IntegerField(required=False, min_value=0, max_value=120)
    profesion = serializers.CharField(max_length=100, required=False)
    especialidad = serializers.CharField(max_length=100, required=False)


class AprendizInput(serializers.Serializer):
    nombre = serializers.CharField(max_length=150)
    documento = serializers.CharField(max_length=30)
    edad = serializers.IntegerField(min_value=0, max_value=120)
    telefono = serializers.CharField(max_length=30)
    email = serializers.CharField(max_length=120)
    direccion = serializers.CharField(max_length=200)


class AprendizUpdateInput(serializers.Serializer):
    nombre = serializers.CharField(max_length=150, required=False)
    edad = serializers.IntegerField(required=False, min_value=0, max_value=120)
    telefono = serializers.CharField(max_length=30, required=False)
    email = serializers.CharField(max_length=120, required=False)
    direccion = serializers.CharField(max_length=200, required=False)


class CursoInput(serializers.Serializer):
    codigo = serializers.CharField(max_length=20)
    nombre = serializers.CharField(max_length=150)
    descripcion = serializers.CharField(max_length=500)
    duracion_horas = serializers.IntegerField(min_value=1)
    modalidad = serializers.ChoiceField(choices=["titulada", "complementaria"])


class CursoUpdateInput(serializers.Serializer):
    nombre = serializers.CharField(max_length=150, required=False)
    descripcion = serializers.CharField(max_length=500, required=False)
    duracion_horas = serializers.IntegerField(required=False, min_value=1)
    modalidad = serializers.ChoiceField(
        choices=["titulada", "complementaria"], required=False
    )


class InscripcionInput(serializers.Serializer):
    documento_aprendiz = serializers.CharField(max_length=30)
    codigo_curso = serializers.CharField(max_length=20)


class EstadoInput(InscripcionInput):
    estado = serializers.ChoiceField(
        choices=["activo", "retirado", "completado"]
    )


class AsignarProfesorInput(serializers.Serializer):
    codigo_profesor = serializers.CharField(max_length=20)


class CalificacionInput(InscripcionInput):
    notas = serializers.ListField(
        child=serializers.FloatField(min_value=0.0, max_value=5.0), min_length=3
    )


class NotaInput(InscripcionInput):
    numero_nota = serializers.IntegerField(min_value=1)
    nueva_nota = serializers.FloatField(min_value=0.0, max_value=5.0)


def profesor_json(profesor):
    return {
        "id": profesor.get_id(),
        "nombre": profesor.get_nombre(),
        "documento": profesor.get_documento(),
        "edad": profesor.get_edad(),
        "profesion": profesor.get_profesion(),
        "codigo": profesor.get_codigo(),
        "especialidad": profesor.get_especialidad(),
        "rol": profesor.obtener_rol(),
    }


def aprendiz_json(aprendiz):
    return {
        "id": aprendiz.get_id(),
        "nombre": aprendiz.get_nombre(),
        "documento": aprendiz.get_documento(),
        "edad": aprendiz.get_edad(),
        "contacto": aprendiz.get_contacto(),
        "rol": aprendiz.obtener_rol(),
    }


def curso_json(curso):
    profesor = curso.get_profesor()
    return {
        "id": curso.get_id(),
        "codigo": curso.get_codigo(),
        "nombre": curso.get_nombre(),
        "descripcion": curso.get_descripcion(),
        "duracion_horas": curso.get_duracion_horas(),
        "modalidad": curso.get_modalidad(),
        "reglas_modalidad": curso.get_reglas_modalidad(),
        "profesor": profesor_json(profesor) if profesor else None,
    }


def inscripcion_json(inscripcion):
    return {
        "id": inscripcion.get_id(),
        "aprendiz": aprendiz_json(inscripcion.get_aprendiz()),
        "curso": curso_json(inscripcion.get_curso()),
        "fecha": inscripcion.get_fecha().isoformat(),
        "estado": inscripcion.get_estado(),
    }


def calificacion_json(calificacion):
    return {
        "id": calificacion.get_id(),
        "inscripcion": inscripcion_json(calificacion.get_inscripcion()),
        "notas": calificacion.get_notas(),
        "promedio": calificacion.calcular_promedio(),
        "aprobado": calificacion.esta_aprobado(),
    }


def informe_json(texto):
    return {"texto": texto, "lineas": texto.splitlines()}
