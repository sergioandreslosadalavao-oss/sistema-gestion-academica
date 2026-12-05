"""Composición del sistema: dominio + adaptador Django ORM."""

import os

import django

from .repositorios.repositorio_django import RepositorioDjango
from .servicios.generador_informes import GeneradorInformes
from .servicios.gestion_academica import GestionAcademica
from .servicios.gestor_aprendices import GestorAprendices
from .servicios.gestor_calificaciones import GestorCalificaciones
from .servicios.gestor_cursos import GestorCursos
from .servicios.gestor_inscripciones import GestorInscripciones
from .servicios.gestor_profesores import GestorProfesores


def configurar_django():
    """Permite usar el dominio desde scripts o desde el servidor de Django."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()


class FabricaDjango:
    """Crea los repositorios ORM y mantiene el mismo patrón de inyección."""

    ENTIDADES = (
        "profesor",
        "aprendiz",
        "curso",
        "inscripcion",
        "calificacion",
    )

    def __init__(self):
        configurar_django()
        self.repositorios = {
            entidad: RepositorioDjango(entidad) for entidad in self.ENTIDADES
        }

    def cerrar(self):
        # Django gestiona el ciclo de la conexión; no se fuerza el cierre.
        return None


def construir_sistema():
    fabrica = FabricaDjango()
    repositorios = fabrica.repositorios
    gestor_profesores = GestorProfesores(repositorios["profesor"])
    gestor_aprendices = GestorAprendices(repositorios["aprendiz"])
    gestor_cursos = GestorCursos(repositorios["curso"])
    gestor_inscripciones = GestorInscripciones(repositorios["inscripcion"])
    gestor_calificaciones = GestorCalificaciones(repositorios["calificacion"])
    return GestionAcademica(
        gestor_profesores,
        gestor_aprendices,
        gestor_cursos,
        gestor_inscripciones,
        gestor_calificaciones,
        GeneradorInformes(),
        repositorios=repositorios,
        fabrica=fabrica,
    )
