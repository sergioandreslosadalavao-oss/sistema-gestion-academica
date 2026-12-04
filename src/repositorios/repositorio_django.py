"""Adaptador de persistencia: Django ORM detrás de ``IRepositorio``.

El dominio (POO/SOLID) no conoce Django: este módulo traduce entre objetos de
dominio y filas ORM. Por eso manager, gestores y reglas de negocio no cambian.
"""

import datetime

from django.db import transaction

from ..interfaces.i_repositorio import IRepositorio
from ..modelos.aprendiz import Aprendiz
from ..modelos.calificacion import Calificacion
from ..modelos.curso import Curso
from ..modelos.inscripcion import Inscripcion
from ..modelos.modalidad import ModalidadCatalogo
from ..modelos.profesor import Profesor


class _ModelosORM:
    """Importa los modelos solo después de ``django.setup()``."""

    def __getattr__(self, nombre):
        from academia import models

        return getattr(models, nombre)


orm = _ModelosORM()


def _dominio_profesor(fila):
    return Profesor(
        fila.id.nombre,
        fila.id.documento,
        fila.id.edad,
        fila.profesion,
        fila.codigo,
        fila.especialidad,
        id=fila.pk,
    )


def _dominio_aprendiz(fila):
    contacto = {
        "telefono": fila.telefono,
        "email": fila.email,
        "direccion": fila.direccion,
    }
    return Aprendiz(
        fila.id.nombre, fila.id.documento, fila.id.edad, contacto, id=fila.pk
    )


def _dominio_curso(fila):
    modalidad = ModalidadCatalogo(fila.id_modalidad.nombre, fila.id_modalidad.reglas)
    curso = Curso(
        fila.codigo,
        fila.nombre,
        fila.descripcion,
        fila.duracion_horas,
        modalidad,
        id=fila.pk,
    )
    if fila.id_profesor_id is not None:
        curso.asignar_profesor(_dominio_profesor(fila.id_profesor))
    return curso


def _dominio_inscripcion(fila):
    inscripcion = Inscripcion(
        _dominio_aprendiz(fila.id_aprendiz),
        _dominio_curso(fila.id_curso),
        fecha=fila.fecha,
        id=fila.pk,
    )
    inscripcion.set_estado(fila.estado)
    return inscripcion


def _dominio_calificacion(fila):
    notas = [
        nota.valor for nota in sorted(fila.nota_set.all(), key=lambda item: item.numero)
    ]
    return Calificacion(
        _dominio_inscripcion(fila.id_inscripcion), notas, id=fila.pk
    )


class RepositorioDjango(IRepositorio):
    """Implementación de ``IRepositorio`` usando los modelos de ``academia``."""

    @staticmethod
    def _modelos():
        return {
            "profesor": orm.Profesor,
            "aprendiz": orm.Aprendiz,
            "curso": orm.Curso,
            "inscripcion": orm.Inscripcion,
            "calificacion": orm.Calificacion,
        }

    HIDRATADORES = {
        "profesor": _dominio_profesor,
        "aprendiz": _dominio_aprendiz,
        "curso": _dominio_curso,
        "inscripcion": _dominio_inscripcion,
        "calificacion": _dominio_calificacion,
    }

    RELACIONES = {
        "profesor": ("id",),
        "aprendiz": ("id",),
        "curso": ("id_modalidad", "id_profesor__id"),
        "inscripcion": (
            "id_aprendiz__id",
            "id_curso__id_modalidad",
            "id_curso__id_profesor__id",
        ),
        "calificacion": (
            "id_inscripcion__id_aprendiz__id",
            "id_inscripcion__id_curso__id_modalidad",
            "id_inscripcion__id_curso__id_profesor__id",
        ),
    }

    BUSQUEDAS = {
        "profesor": {"get_id": "pk", "get_documento": "id__documento", "get_codigo": "codigo"},
        "aprendiz": {"get_id": "pk", "get_documento": "id__documento"},
        "curso": {"get_id": "pk", "get_codigo": "codigo"},
        "inscripcion": {"get_id": "pk"},
        "calificacion": {"get_id": "pk"},
    }

    def __init__(self, entidad):
        if entidad not in self._modelos():
            raise ValueError(f"Entidad de repositorio desconocida: {entidad}.")
        self.__entidad = entidad

    def __consulta(self):
        consulta = self._modelos()[self.__entidad].objects.select_related(
            *self.RELACIONES[self.__entidad]
        )
        if self.__entidad == "calificacion":
            consulta = consulta.prefetch_related("nota_set")
        return consulta

    def __hidratar(self, fila):
        return self.HIDRATADORES[self.__entidad](fila)

    def listar(self):
        return [self.__hidratar(fila) for fila in self.__consulta().all()]

    def buscar(self, nombre_metodo, valor):
        campos = self.BUSQUEDAS[self.__entidad]
        if nombre_metodo not in campos:
            raise ValueError(
                f"{self.__entidad} no admite búsqueda por {nombre_metodo}."
            )
        filas = self.__consulta().filter(**{campos[nombre_metodo]: valor})
        return [self.__hidratar(fila) for fila in filas]

    def existe(self, nombre_metodo, valor):
        return bool(self.buscar(nombre_metodo, valor))

    def buscar_por_id(self, id):
        resultados = self.buscar("get_id", id)
        return resultados[0] if resultados else None

    def actualizar(self, entidad):
        self.guardar(entidad)

    def eliminar(self, entidad_o_id):
        id = (
            entidad_o_id.get_id()
            if hasattr(entidad_o_id, "get_id")
            else entidad_o_id
        )
        if id is None:
            raise ValueError("No se puede eliminar una entidad sin identificador.")
        modelo = self._modelos()[self.__entidad]
        # La especialización comparte PK con persona: borrar la persona aplica CASCADE.
        if self.__entidad in ("profesor", "aprendiz"):
            orm.Persona.objects.filter(pk=id).delete()
        else:
            modelo.objects.filter(pk=id).delete()

    def guardar(self, entidad):
        metodo = getattr(self, f"_guardar_{self.__entidad}")
        metodo(entidad)

    def _guardar_profesor(self, profesor):
        persona = orm.Persona(
            tipo=orm.TIPO_PROFESOR,
            nombre=profesor.get_nombre(),
            documento=profesor.get_documento(),
            edad=profesor.get_edad(),
        )
        id = profesor.get_id()
        if id is None:
            persona.save()
            registro = orm.Profesor(
                id=persona,
                codigo=profesor.get_codigo(),
                profesion=profesor.get_profesion(),
                especialidad=profesor.get_especialidad(),
            )
            registro.save()
            profesor.set_id(registro.pk)
            return
        registro = orm.Profesor.objects.get(pk=id)
        self.__sincronizar_persona(registro.id, profesor)
        registro.codigo = profesor.get_codigo()
        registro.profesion = profesor.get_profesion()
        registro.especialidad = profesor.get_especialidad()
        registro.save()

    def _guardar_aprendiz(self, aprendiz):
        contacto = aprendiz.get_contacto()
        persona = orm.Persona(
            tipo=orm.TIPO_APRENDIZ,
            nombre=aprendiz.get_nombre(),
            documento=aprendiz.get_documento(),
            edad=aprendiz.get_edad(),
        )
        id = aprendiz.get_id()
        if id is None:
            persona.save()
            registro = orm.Aprendiz(
                id=persona,
                telefono=contacto["telefono"],
                email=contacto["email"],
                direccion=contacto["direccion"],
            )
            registro.save()
            aprendiz.set_id(registro.pk)
            return
        registro = orm.Aprendiz.objects.get(pk=id)
        self.__sincronizar_persona(registro.id, aprendiz)
        registro.telefono = contacto["telefono"]
        registro.email = contacto["email"]
        registro.direccion = contacto["direccion"]
        registro.save()

    @staticmethod
    def __sincronizar_persona(persona, entidad):
        persona.nombre = entidad.get_nombre()
        persona.documento = entidad.get_documento()
        persona.edad = entidad.get_edad()
        persona.save()

    def _guardar_curso(self, curso):
        modalidad = orm.Modalidad.objects.get(nombre=curso.get_modalidad())
        profesor = curso.get_profesor()
        id_profesor = None
        if profesor is not None:
            id_profesor = profesor.get_id()
            if id_profesor is None:
                raise ValueError("El profesor debe estar persistido antes de asignarlo.")
        datos = {
            "codigo": curso.get_codigo(),
            "nombre": curso.get_nombre(),
            "descripcion": curso.get_descripcion(),
            "duracion_horas": curso.get_duracion_horas(),
            "id_modalidad": modalidad,
            "id_profesor_id": id_profesor,
        }
        id = curso.get_id()
        if id is None:
            registro = orm.Curso.objects.create(**datos)
            curso.set_id(registro.pk)
        else:
            orm.Curso.objects.filter(pk=id).update(**datos)

    def _guardar_inscripcion(self, inscripcion):
        id_aprendiz = inscripcion.get_aprendiz().get_id()
        id_curso = inscripcion.get_curso().get_id()
        if id_aprendiz is None or id_curso is None:
            raise ValueError("Aprendiz y curso deben estar persistidos antes de inscribir.")
        fecha = inscripcion.get_fecha()
        if isinstance(fecha, datetime.datetime):
            fecha = fecha.date()
        datos = {
            "id_aprendiz_id": id_aprendiz,
            "id_curso_id": id_curso,
            "fecha": fecha,
            "estado": inscripcion.get_estado(),
        }
        id = inscripcion.get_id()
        if id is None:
            registro = orm.Inscripcion.objects.create(**datos)
            inscripcion.set_id(registro.pk)
        else:
            orm.Inscripcion.objects.filter(pk=id).update(**datos)

    def _guardar_calificacion(self, calificacion):
        id_inscripcion = calificacion.get_inscripcion().get_id()
        if id_inscripcion is None:
            raise ValueError("La inscripción debe estar persistida antes de calificar.")
        id = calificacion.get_id()
        if id is None:
            registro = orm.Calificacion.objects.create(id_inscripcion_id=id_inscripcion)
            calificacion.set_id(registro.pk)
        else:
            orm.Calificacion.objects.filter(pk=id).update(
                id_inscripcion_id=id_inscripcion
            )
            registro = orm.Calificacion.objects.get(pk=id)
        with transaction.atomic():
            orm.Nota.objects.filter(id_calificacion_id=registro.pk).delete()
            orm.Nota.objects.bulk_create(
                [
                    orm.Nota(id_calificacion_id=registro.pk, numero=numero, valor=valor)
                    for numero, valor in enumerate(calificacion.get_notas(), start=1)
                ]
            )
