"""Vistas REST construidas sobre DRF sin ModelViewSet: cada método llama al
dominio a través de ``GestionAcademica``.
"""

from functools import wraps

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from src.fabrica import construir_sistema

from . import serializers as esquemas


def responder_error(exc):
    mensaje = str(exc)
    if "No existe" in mensaje:
        codigo = status.HTTP_404_NOT_FOUND
    elif "Ya existe" in mensaje or "ya está" in mensaje:
        codigo = status.HTTP_409_CONFLICT
    else:
        codigo = status.HTTP_400_BAD_REQUEST
    return Response({"error": mensaje}, status=codigo)


def con_sistema(funcion):
    @wraps(funcion)
    def envuelto(self, request, *args, **kwargs):
        self.sistema = construir_sistema()
        try:
            return funcion(self, request, *args, **kwargs)
        except (ValueError, TypeError, IndexError) as exc:
            return responder_error(exc)

    return envuelto


class BaseAPIView(APIView):
    authentication_classes = []

    def parametro(self, request, nombre):
        valor = request.query_params.get(nombre)
        if not valor:
            raise ValueError(f"Falta el parámetro obligatorio '{nombre}'.")
        return valor


class HealthView(BaseAPIView):
    def get(self, request):
        return Response({"status": "ok", "persistencia": "Django ORM / PostgreSQL"})


class ProfesoresView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(
            [esquemas.profesor_json(p) for p in self.sistema.listar_profesores()]
        )

    @con_sistema
    def post(self, request):
        datos = esquemas.ProfesorInput(data=request.data)
        datos.is_valid(raise_exception=True)
        profesor = self.sistema.registrar_profesor(**datos.validated_data)
        return Response(
            {"mensaje": "Profesor registrado.", "profesor": esquemas.profesor_json(profesor)},
            status=status.HTTP_201_CREATED,
        )


class ProfesorDetalleView(BaseAPIView):
    @con_sistema
    def get(self, request, documento):
        profesores = self.sistema.buscar_profesor_por_documento(documento)
        if not profesores:
            raise ValueError("No existe un profesor con ese documento.")
        return Response(esquemas.profesor_json(profesores[0]))

    @con_sistema
    def put(self, request, documento):
        datos = esquemas.ProfesorUpdateInput(data=request.data)
        datos.is_valid(raise_exception=True)
        profesor = self.sistema.actualizar_profesor(documento, datos.validated_data)
        return Response(esquemas.profesor_json(profesor))

    @con_sistema
    def delete(self, request, documento):
        profesores = self.sistema.buscar_profesor_por_documento(documento)
        if not profesores:
            raise ValueError("No existe un profesor con ese documento.")
        self.sistema.eliminar_profesor(profesores[0].get_codigo())
        return Response(status=status.HTTP_204_NO_CONTENT)


class CursosDeProfesorView(BaseAPIView):
    @con_sistema
    def get(self, request, documento):
        profesores = self.sistema.buscar_profesor_por_documento(documento)
        if not profesores:
            raise ValueError("No existe un profesor con ese documento.")
        cursos = self.sistema.consultar_cursos_de_profesor(profesores[0].get_codigo())
        return Response([esquemas.curso_json(curso) for curso in cursos])


class AprendicesView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(
            [esquemas.aprendiz_json(a) for a in self.sistema.listar_aprendices()]
        )

    @con_sistema
    def post(self, request):
        datos = esquemas.AprendizInput(data=request.data)
        datos.is_valid(raise_exception=True)
        aprendiz = self.sistema.registrar_aprendiz(**datos.validated_data)
        return Response(
            {"mensaje": "Aprendiz registrado.", "aprendiz": esquemas.aprendiz_json(aprendiz)},
            status=status.HTTP_201_CREATED,
        )


class AprendizDetalleView(BaseAPIView):
    @con_sistema
    def get(self, request, documento):
        aprendices = self.sistema.buscar_aprendiz_por_documento(documento)
        if not aprendices:
            raise ValueError("No existe un aprendiz con ese documento.")
        return Response(esquemas.aprendiz_json(aprendices[0]))

    @con_sistema
    def put(self, request, documento):
        datos = esquemas.AprendizUpdateInput(data=request.data)
        datos.is_valid(raise_exception=True)
        aprendiz = self.sistema.actualizar_aprendiz(documento, datos.validated_data)
        return Response(esquemas.aprendiz_json(aprendiz))

    @con_sistema
    def delete(self, request, documento):
        self.sistema.eliminar_aprendiz(documento)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CursosDeAprendizView(BaseAPIView):
    @con_sistema
    def get(self, request, documento):
        cursos = self.sistema.listar_cursos_de_aprendiz(documento)
        return Response([esquemas.curso_json(curso) for curso in cursos])


class ModalidadesView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(self.sistema.obtener_modalidades())


class CursosView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response([esquemas.curso_json(c) for c in self.sistema.listar_cursos()])

    @con_sistema
    def post(self, request):
        datos = esquemas.CursoInput(data=request.data)
        datos.is_valid(raise_exception=True)
        curso = self.sistema.registrar_curso(**datos.validated_data)
        return Response(
            {"mensaje": "Curso creado.", "curso": esquemas.curso_json(curso)},
            status=status.HTTP_201_CREATED,
        )


class CursoDetalleView(BaseAPIView):
    @con_sistema
    def get(self, request, codigo):
        cursos = self.sistema.buscar_curso_por_codigo(codigo)
        if not cursos:
            raise ValueError("No existe un curso con ese código.")
        return Response(esquemas.curso_json(cursos[0]))

    @con_sistema
    def put(self, request, codigo):
        datos = esquemas.CursoUpdateInput(data=request.data)
        datos.is_valid(raise_exception=True)
        curso = self.sistema.actualizar_curso(codigo, datos.validated_data)
        return Response(esquemas.curso_json(curso))

    @con_sistema
    def delete(self, request, codigo):
        self.sistema.eliminar_curso(codigo)
        return Response(status=status.HTTP_204_NO_CONTENT)


class AprendicesDeCursoView(BaseAPIView):
    @con_sistema
    def get(self, request, codigo):
        aprendices = self.sistema.listar_aprendices_de_curso(codigo)
        return Response([esquemas.aprendiz_json(a) for a in aprendices])


class AsignarProfesorView(BaseAPIView):
    @con_sistema
    def post(self, request, codigo):
        datos = esquemas.AsignarProfesorInput(data=request.data)
        datos.is_valid(raise_exception=True)
        self.sistema.asignar_profesor_a_curso(codigo, datos.validated_data["codigo_profesor"])
        curso = self.sistema.buscar_curso_por_codigo(codigo)[0]
        return Response(esquemas.curso_json(curso))


class InscripcionesView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(
            [esquemas.inscripcion_json(i) for i in self.sistema.listar_inscripciones()]
        )

    @con_sistema
    def post(self, request):
        datos = esquemas.InscripcionInput(data=request.data)
        datos.is_valid(raise_exception=True)
        inscripcion = self.sistema.inscribir_aprendiz(**datos.validated_data)
        return Response(
            {
                "mensaje": "Inscripción registrada.",
                "inscripcion": esquemas.inscripcion_json(inscripcion),
            },
            status=status.HTTP_201_CREATED,
        )


class InscripcionDetalleView(BaseAPIView):
    @con_sistema
    def get(self, request, documento, codigo):
        return Response(
            esquemas.inscripcion_json(self.sistema.obtener_inscripcion(documento, codigo))
        )

    @con_sistema
    def patch(self, request, documento, codigo):
        datos = esquemas.EstadoInput(
            data={**request.data, "documento_aprendiz": documento, "codigo_curso": codigo}
        )
        datos.is_valid(raise_exception=True)
        inscripcion = self.sistema.cambiar_estado_inscripcion(
            documento, codigo, datos.validated_data["estado"]
        )
        return Response(esquemas.inscripcion_json(inscripcion))

    @con_sistema
    def delete(self, request, documento, codigo):
        self.sistema.eliminar_inscripcion(documento, codigo)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CalificacionesView(BaseAPIView):
    @con_sistema
    def get(self, request):
        documento = self.parametro(request, "documento")
        curso = self.parametro(request, "curso")
        calificacion = self.sistema.obtener_calificacion(documento, curso)
        return Response(esquemas.calificacion_json(calificacion))

    @con_sistema
    def post(self, request):
        datos = esquemas.CalificacionInput(data=request.data)
        datos.is_valid(raise_exception=True)
        calificacion = self.sistema.registrar_calificaciones(**datos.validated_data)
        return Response(
            esquemas.calificacion_json(calificacion), status=status.HTTP_201_CREATED
        )

    @con_sistema
    def put(self, request):
        datos = esquemas.NotaInput(data=request.data)
        datos.is_valid(raise_exception=True)
        self.sistema.modificar_nota(
            datos.validated_data["documento_aprendiz"],
            datos.validated_data["codigo_curso"],
            datos.validated_data["numero_nota"],
            datos.validated_data["nueva_nota"],
        )
        calificacion = self.sistema.obtener_calificacion(
            datos.validated_data["documento_aprendiz"],
            datos.validated_data["codigo_curso"],
        )
        return Response(esquemas.calificacion_json(calificacion))

    @con_sistema
    def delete(self, request):
        entrada = request.query_params.dict()
        datos_json = request.data if isinstance(request.data, dict) else request.data.dict()
        entrada.update(datos_json or {})
        datos = esquemas.InscripcionInput(data=entrada)
        datos.is_valid(raise_exception=True)
        self.sistema.eliminar_calificacion(
            datos.validated_data["documento_aprendiz"],
            datos.validated_data["codigo_curso"],
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class RendimientoView(BaseAPIView):
    @con_sistema
    def get(self, request):
        documento = self.parametro(request, "documento")
        curso = self.parametro(request, "curso")
        calificacion = self.sistema.obtener_calificacion(documento, curso)
        return Response(
            {
                "promedio": calificacion.calcular_promedio(),
                "aprobado": calificacion.esta_aprobado(),
                "notas": calificacion.get_notas(),
                "resumen": calificacion.mostrar_resumen(),
            }
        )


class InformeAprendizView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(
            esquemas.informe_json(
                self.sistema.generar_informe_por_aprendiz(
                    self.parametro(request, "documento")
                )
            )
        )


class InformeCursoView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(
            esquemas.informe_json(
                self.sistema.generar_informe_por_curso(self.parametro(request, "codigo"))
            )
        )


class InformeGeneralView(BaseAPIView):
    @con_sistema
    def get(self, request):
        return Response(esquemas.informe_json(self.sistema.generar_informe_general()))
