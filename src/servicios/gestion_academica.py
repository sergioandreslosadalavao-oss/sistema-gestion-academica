from ..modelos.aprendiz import Aprendiz
from ..modelos.calificacion import Calificacion
from ..modelos.inscripcion import Inscripcion
from ..modelos.profesor import Profesor


class GestionAcademica:
    def __init__(
        self,
        gestor_profesores,
        gestor_aprendices,
        gestor_cursos,
        gestor_inscripciones,
        gestor_calificaciones,
        generador_informes
    ):
        self.__gestor_profesores = gestor_profesores
        self.__gestor_aprendices = gestor_aprendices
        self.__gestor_cursos = gestor_cursos
        self.__gestor_inscripciones = gestor_inscripciones
        self.__gestor_calificaciones = gestor_calificaciones
        self.__generador_informes = generador_informes

    def registrar_profesor(self, nombre, documento, edad, profesion, codigo, especialidad):
        profesor = Profesor(nombre, documento, edad, profesion, codigo, especialidad)
        self.__gestor_profesores.registrar(profesor)
        return profesor

    def listar_profesores(self):
        return self.__gestor_profesores.listar()

    def buscar_profesor_por_documento(self, documento):
        return self.__gestor_profesores.buscar_por_documento(documento)

    def consultar_cursos_de_profesor(self, codigo_profesor):
        return self.__gestor_cursos.listar_por_profesor(codigo_profesor)

    def registrar_aprendiz(self, nombre, documento, edad, telefono, email, direccion):
        contacto = {"telefono": telefono, "email": email, "direccion": direccion}
        aprendiz = Aprendiz(nombre, documento, edad, contacto)
        self.__gestor_aprendices.registrar(aprendiz)
        return aprendiz

    def listar_aprendices(self):
        return self.__gestor_aprendices.listar()

    def buscar_aprendiz_por_documento(self, documento):
        return self.__gestor_aprendices.buscar_por_documento(documento)

    def obtener_modalidades(self):
        return [modalidad.obtener_nombre() for modalidad in self.__gestor_cursos.obtener_modalidades()]

    def registrar_curso(self, codigo, nombre, descripcion, duracion_horas, modalidad):
        curso = self.__gestor_cursos.crear_curso(
            codigo, nombre, descripcion, duracion_horas, modalidad
        )
        self.__gestor_cursos.registrar(curso)
        return curso

    def asignar_profesor_a_curso(self, codigo_curso, codigo_profesor):
        profesores = self.__gestor_profesores.buscar_por_codigo(codigo_profesor)
        if not profesores:
            raise ValueError("No existe un profesor con ese código.")
        self.__gestor_cursos.asignar_profesor(codigo_curso, profesores[0])

    def listar_cursos(self):
        return self.__gestor_cursos.listar()

    def buscar_curso_por_codigo(self, codigo):
        return self.__gestor_cursos.buscar_por_codigo(codigo)

    def inscribir_aprendiz(self, documento_aprendiz, codigo_curso):
        aprendiz = self.__obtener_aprendiz(documento_aprendiz)
        curso = self.__obtener_curso(codigo_curso)
        inscripcion = Inscripcion(aprendiz, curso)
        self.__gestor_inscripciones.registrar(inscripcion)
        return inscripcion

    def listar_cursos_de_aprendiz(self, documento_aprendiz):
        return self.__gestor_inscripciones.listar_cursos_de_aprendiz(documento_aprendiz)

    def listar_aprendices_de_curso(self, codigo_curso):
        return self.__gestor_inscripciones.listar_aprendices_de_curso(codigo_curso)

    def obtener_cantidad_minima_notas(self):
        return Calificacion.CANTIDAD_MINIMA_NOTAS

    def registrar_calificaciones(self, documento_aprendiz, codigo_curso, notas):
        inscripcion = self.__obtener_inscripcion(documento_aprendiz, codigo_curso)
        calificacion = Calificacion(inscripcion, notas)
        self.__gestor_calificaciones.registrar(calificacion)
        return calificacion

    def modificar_nota(self, documento_aprendiz, codigo_curso, numero_nota, nueva_nota):
        inscripcion = self.__obtener_inscripcion(documento_aprendiz, codigo_curso)
        self.__gestor_calificaciones.modificar_nota(
            inscripcion, numero_nota - 1, nueva_nota
        )

    def consultar_rendimiento(self, documento_aprendiz, codigo_curso):
        calificacion = self.__obtener_calificacion(documento_aprendiz, codigo_curso)
        calificacion.validar_cantidad_notas()
        return calificacion.mostrar_resumen()

    def consultar_notas(self, documento_aprendiz, codigo_curso):
        calificacion = self.__obtener_calificacion(documento_aprendiz, codigo_curso)
        return calificacion.get_notas()

    def generar_informe_por_aprendiz(self, documento_aprendiz):
        return self.__generador_informes.informe_por_aprendiz(
            documento_aprendiz, self.__gestor_calificaciones.listar()
        )

    def generar_informe_por_curso(self, codigo_curso):
        return self.__generador_informes.informe_por_curso(
            codigo_curso, self.__gestor_calificaciones.listar()
        )

    def generar_informe_general(self):
        return self.__generador_informes.informe_general(
            self.__gestor_calificaciones.listar()
        )

    def __obtener_aprendiz(self, documento):
        aprendices = self.__gestor_aprendices.buscar_por_documento(documento)
        if not aprendices:
            raise ValueError("No existe un aprendiz con ese documento.")
        return aprendices[0]

    def __obtener_curso(self, codigo):
        cursos = self.__gestor_cursos.buscar_por_codigo(codigo)
        if not cursos:
            raise ValueError("No existe un curso con ese código.")
        return cursos[0]

    def __obtener_inscripcion(self, documento, codigo_curso):
        inscripcion = self.__gestor_inscripciones.buscar(documento, codigo_curso)
        if inscripcion is None:
            raise ValueError("No existe una inscripción con esos datos.")
        return inscripcion

    def __obtener_calificacion(self, documento, codigo_curso):
        inscripcion = self.__obtener_inscripcion(documento, codigo_curso)
        calificacion = self.__gestor_calificaciones.buscar_por_inscripcion(inscripcion)
        if calificacion is None:
            raise ValueError("No hay calificaciones registradas para esa inscripción.")
        return calificacion
