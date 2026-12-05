"""Pruebas de los endpoints REST: códigos, JSON, reglas e integridad."""

from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from academia.models import Calificacion, Curso, Inscripcion, Nota, Persona


class ApiRestTest(APITestCase):
    def setUp(self):
        self.cliente = APIClient()

    def _crear_profesor(self):
        return self.cliente.post(
            "/api/profesores/",
            {
                "nombre": "Ana Pérez",
                "documento": "1001",
                "edad": 35,
                "profesion": "Ingeniera",
                "codigo": "P01",
                "especialidad": "Python",
            },
            format="json",
        )

    def _crear_aprendiz(self, documento="2001"):
        return self.cliente.post(
            "/api/aprendices/",
            {
                "nombre": "Juan Gómez",
                "documento": documento,
                "edad": 20,
                "telefono": "3001234567",
                "email": "juan@correo.com",
                "direccion": "Calle 1",
            },
            format="json",
        )

    def _crear_curso(self):
        return self.cliente.post(
            "/api/cursos/",
            {
                "codigo": "C01",
                "nombre": "Python Básico",
                "descripcion": "Curso introductorio",
                "duracion_horas": 40,
                "modalidad": "titulada",
            },
            format="json",
        )

    def _sembrar(self):
        self._crear_profesor()
        self._crear_aprendiz()
        self._crear_curso()
        self.cliente.post("/api/cursos/C01/profesor/", {"codigo_profesor": "P01"}, format="json")
        self.cliente.post(
            "/api/inscripciones/",
            {"documento_aprendiz": "2001", "codigo_curso": "C01"},
            format="json",
        )
        self.cliente.post(
            "/api/calificaciones/",
            {
                "documento_aprendiz": "2001",
                "codigo_curso": "C01",
                "notas": [4.0, 3.5, 5.0],
            },
            format="json",
        )

    def test_health_y_listas_vacias(self):
        respuesta = self.cliente.get("/api/health/")
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertEqual(respuesta.json()["status"], "ok")
        self.assertEqual(self.cliente.get("/api/profesores/").json(), [])
        self.assertEqual(self.cliente.get("/api/modalidades/").json(), ["titulada", "complementaria"])

    def test_codigos_y_errores(self):
        self.assertEqual(self._crear_profesor().status_code, status.HTTP_201_CREATED)
        respuesta = self.cliente.get("/api/profesores/1001/")
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertEqual(respuesta.json()["codigo"], "P01")
        self.assertEqual(
            self._crear_profesor().status_code, status.HTTP_409_CONFLICT
        )
        self.assertEqual(
            self.cliente.get("/api/profesores/9999/").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        invalida = self.cliente.post(
            "/api/profesores/",
            {"nombre": "", "documento": "1002", "edad": 35},
            format="json",
        )
        self.assertEqual(invalida.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nombre", invalida.json())

    def test_flujo_academico_completo(self):
        self._sembrar()
        curso = self.cliente.get("/api/cursos/C01/").json()
        self.assertEqual(curso["profesor"]["codigo"], "P01")
        self.assertEqual(curso["modalidad"], "titulada")
        self.assertEqual(len(self.cliente.get("/api/cursos/C01/aprendices/").json()), 1)
        self.assertEqual(len(self.cliente.get("/api/profesores/1001/cursos/").json()), 1)
        rendimiento = self.cliente.get("/api/rendimiento/?documento=2001&curso=C01")
        self.assertEqual(rendimiento.status_code, status.HTTP_200_OK)
        self.assertEqual(rendimiento.json()["promedio"], 4.17)
        self.assertTrue(rendimiento.json()["aprobado"])
        informe = self.cliente.get("/api/informes/general/").json()
        self.assertIn("Promedio general: 4.17", informe["texto"])

    def test_modificar_estado_y_nota(self):
        self._sembrar()
        cambio = self.cliente.patch(
            "/api/inscripciones/2001/C01/",
            {"estado": "completado"},
            format="json",
        )
        self.assertEqual(cambio.status_code, status.HTTP_200_OK)
        self.assertEqual(cambio.json()["estado"], "completado")
        nota = self.cliente.put(
            "/api/calificaciones/",
            {
                "documento_aprendiz": "2001",
                "codigo_curso": "C01",
                "numero_nota": 2,
                "nueva_nota": 1.0,
            },
            format="json",
        )
        self.assertEqual(nota.status_code, status.HTTP_200_OK)
        self.assertEqual(nota.json()["notas"], [4.0, 1.0, 5.0])
        self.assertEqual(Nota.objects.count(), 3)

    def test_relacion_muchos_a_muchos_y_reglas(self):
        self._crear_aprendiz("2001")
        self._crear_aprendiz("2002")
        self._crear_curso()
        self.cliente.post(
            "/api/cursos/",
            {
                "codigo": "C02",
                "nombre": "SQL",
                "descripcion": "Base de datos",
                "duracion_horas": 30,
                "modalidad": "complementaria",
            },
            format="json",
        )
        for documento, codigo in [("2001", "C01"), ("2001", "C02"), ("2002", "C01")]:
            self.assertEqual(
                self.cliente.post(
                    "/api/inscripciones/",
                    {"documento_aprendiz": documento, "codigo_curso": codigo},
                    format="json",
                ).status_code,
                status.HTTP_201_CREATED,
            )
        self.assertEqual(len(self.cliente.get("/api/aprendices/2001/cursos/").json()), 2)
        self.assertEqual(len(self.cliente.get("/api/cursos/C01/aprendices/").json()), 2)
        self.assertEqual(
            self.cliente.post(
                "/api/inscripciones/",
                {"documento_aprendiz": "2001", "codigo_curso": "C01"},
                format="json",
            ).status_code,
            status.HTTP_409_CONFLICT,
        )
        notas_cortas = self.cliente.post(
            "/api/calificaciones/",
            {
                "documento_aprendiz": "2001",
                "codigo_curso": "C01",
                "notas": [4.0, 5.0],
            },
            format="json",
        )
        self.assertEqual(notas_cortas.status_code, status.HTTP_400_BAD_REQUEST)
        nota_invalida = self.cliente.post(
            "/api/calificaciones/",
            {
                "documento_aprendiz": "2001",
                "codigo_curso": "C01",
                "notas": [4.0, 5.0, 6.0],
            },
            format="json",
        )
        self.assertEqual(nota_invalida.status_code, status.HTTP_400_BAD_REQUEST)

    def test_eliminacion_y_persistencia(self):
        self._sembrar()
        self.assertEqual(
            self.cliente.delete(
                "/api/calificaciones/?documento_aprendiz=2001&codigo_curso=C01"
            ).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(Calificacion.objects.count(), 0)
        self.assertEqual(Nota.objects.count(), 0)
        self.assertEqual(
            self.cliente.delete("/api/inscripciones/2001/C01/").status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(Inscripcion.objects.count(), 0)
        self.assertEqual(
            self.cliente.delete("/api/cursos/C01/").status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(Curso.objects.count(), 0)
        self.assertEqual(
            self.cliente.delete("/api/aprendices/2001/").status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(Persona.objects.count(), 1)
        self.assertEqual(
            self.cliente.delete("/api/profesores/1001/").status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(Persona.objects.count(), 0)
