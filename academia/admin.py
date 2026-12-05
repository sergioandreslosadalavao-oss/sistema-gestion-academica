"""Registro de modelos académicos en el panel de administración de Django."""

from django.contrib import admin

from .models import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Nota,
    Persona,
    Profesor,
)


@admin.register(Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ("id", "tipo", "nombre", "documento", "edad")
    list_filter = ("tipo",)
    search_fields = ("nombre", "documento")


@admin.register(Profesor)
class ProfesorAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "profesion", "especialidad")
    search_fields = ("codigo", "profesion", "especialidad")


@admin.register(Aprendiz)
class AprendizAdmin(admin.ModelAdmin):
    list_display = ("id", "telefono", "email", "direccion")
    search_fields = ("telefono", "email")


@admin.register(Modalidad)
class ModalidadAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "reglas")


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nombre", "duracion_horas", "id_modalidad", "id_profesor")
    list_filter = ("id_modalidad",)
    search_fields = ("codigo", "nombre")


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ("id", "id_aprendiz", "id_curso", "fecha", "estado")
    list_filter = ("estado",)


@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = ("id", "id_inscripcion")


@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    list_display = ("id", "id_calificacion", "numero", "valor")
