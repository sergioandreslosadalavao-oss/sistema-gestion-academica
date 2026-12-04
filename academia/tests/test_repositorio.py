"""Pruebas de la capa de persistencia Django y su integración con el dominio."""

import datetime

from django.db import IntegrityError, connection, transaction
from django.test import TestCase

from academia.models import Calificacion, Inscripcion, Nota, Persona, Profesor
from src.fabrica import construir_sistema


class RepositorioDjangoTest(TestCase):
    def setUp(self):
        self.sistema = construir_sistema()

    def _sembrar(self):
        self.sistema.registrar_profesor("Ana Pérez", "1001", 35, "Ingeniera", "P01", "Python")
        self.sistema.registrar_aprendiz("Juan Gómez", "2001", 20, "3001234567", "juan@correo.com", "Calle 1")
        self.sistema.registrar_curso("C01", "Python Básico", "Curso introductorio", 40, "titulada")
        self.sistema.asignar_profesor_a_curso("C01", "P01")
        self.sistema.inscribir_aprendiz("2001", "C01")
        self.sistema.registrar_calificaciones("2001", "C01", [4.0, 3.5, 5.0])

    def test_insercion_y_consulta(self):
        self._sembrar()
        self.assertEqual(len(self.sistema.listar_profesores()), 1)
        self.assertEqual(len(self.sistema.listar_aprendices()), 1)
        self.assertEqual(len(self.sistema.listar_cursos()), 1)
        self.assertEqual(
            self.sistema.buscar_profesor_por_documento("1001")[0].get_codigo(), "P01"
        )
        curso = self.sistema.buscar_curso_por_codigo("C01")[0]
        self.assertEqual(curso.get_profesor().get_nombre(), "Ana Pérez")
        self.assertEqual(curso.get_modalidad(), "titulada")
        self.assertEqual(len(self.sistema.consultar_notas("2001", "C01")), 3)

    def test_persistencia_entre_instancias(self):
        self._sembrar()
        otro = construir_sistema()
        self.assertEqual(len(otro.listar_profesores()), 1)
        self.assertEqual(
            otro.consultar_rendimiento("2001", "C01"), "Promedio: 4.17 | APROBADO"
        )

    def test_actualizacion_persistida(self):
        self._sembrar()
        self.sistema.modificar_nota("2001", "C01", 2, 1.0)
        self.sistema.cambiar_estado_inscripcion("2001", "C01", "completado")
        otro = construir_sistema()
        self.assertEqual(otro.consultar_notas("2001", "C01"), [4.0, 1.0, 5.0])
        self.assertEqual(
            otro.obtener_inscripcion("2001", "C01").get_estado(), "completado"
        )
        self.assertEqual(
            otro.obtener_inscripcion("2001", "C01").get_fecha(), datetime.date.today()
        )

    def test_eliminacion_y_cascadas(self):
        self._sembrar()
        self.sistema.eliminar_profesor("P01")
        self.assertIsNone(self.sistema.buscar_curso_por_codigo("C01")[0].get_profesor())
        self.sistema.eliminar_inscripcion("2001", "C01")
        self.assertEqual(self.sistema.listar_inscripciones(), [])
        self.assertEqual(Calificacion.objects.count(), 0)
        self.assertEqual(Nota.objects.count(), 0)

    def test_integridad_de_restricciones(self):
        repositorio = self.sistema.repositorios["profesor"]
        from src.modelos.profesor import Profesor

        repositorio.guardar(Profesor("Ana", "1001", 35, "Ing", "P01", "Python"))
        with self.assertRaises(IntegrityError), transaction.atomic():
            repositorio.guardar(Profesor("Otra", "1001", 30, "Ing", "P02", "Python"))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Nota.objects.create(id_calificacion_id=1, numero=1, valor=6.0)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Inscripcion.objects.create(
                id_aprendiz_id=999, id_curso_id=999, fecha=datetime.date.today()
            )
            # SQLite difiere la validación de FK: se fuerza dentro del atomic.
            connection.check_constraints()
        self.assertEqual(Persona.objects.count(), 1)

    def test_relacion_muchos_a_muchos(self):
        self.sistema.registrar_aprendiz("Juan Gómez", "2001", 20, "3001234567", "juan@correo.com", "Calle 1")
        self.sistema.registrar_aprendiz("Ana Díaz", "2002", 22, "3007654321", "ana@correo.com", "Calle 2")
        self.sistema.registrar_curso("C01", "Python", "Intro", 40, "titulada")
        self.sistema.registrar_curso("C02", "SQL", "Base de datos", 30, "complementaria")
        self.sistema.inscribir_aprendiz("2001", "C01")
        self.sistema.inscribir_aprendiz("2001", "C02")
        self.sistema.inscribir_aprendiz("2002", "C01")
        self.assertEqual(len(self.sistema.listar_cursos_de_aprendiz("2001")), 2)
        self.assertEqual(len(self.sistema.listar_aprendices_de_curso("C01")), 2)
        with self.assertRaises(ValueError):
            self.sistema.inscribir_aprendiz("2001", "C01")

    def test_reglas_de_negocio_con_persistencia(self):
        self._sembrar()
        with self.assertRaises(ValueError):
            self.sistema.registrar_curso("C01", "Otro", "Desc", 10, "titulada")
        with self.assertRaises(ValueError):
            self.sistema.registrar_calificaciones("2001", "C01", [4.0, 5.0])
        with self.assertRaises(ValueError):
            self.sistema.cambiar_estado_inscripcion("2001", "C01", "invalido")
        self.assertEqual(Profesor.objects.count(), 1)
