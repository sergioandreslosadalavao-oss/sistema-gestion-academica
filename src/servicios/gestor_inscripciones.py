from ..interfaces.i_gestionable import IGestionable
from ..modelos.inscripcion import Inscripcion


class GestorInscripciones(IGestionable):
    def __init__(self, repositorio):
        self.__repositorio = repositorio

    def registrar(self, inscripcion):
        if not isinstance(inscripcion, Inscripcion):
            raise TypeError("Solo se pueden registrar objetos Inscripcion.")
        if self.existe(
            inscripcion.get_aprendiz().get_documento(),
            inscripcion.get_curso().get_codigo()
        ):
            raise ValueError("El aprendiz ya está inscrito en este curso.")
        self.__repositorio.guardar(inscripcion)

    def listar(self):
        return self.__repositorio.listar()

    def existe(self, documento_aprendiz, codigo_curso):
        return self.buscar(documento_aprendiz, codigo_curso) is not None

    def buscar(self, documento_aprendiz, codigo_curso):
        for inscripcion in self.listar():
            if (
                inscripcion.get_aprendiz().get_documento() == documento_aprendiz
                and inscripcion.get_curso().get_codigo() == codigo_curso
            ):
                return inscripcion
        return None

    def listar_cursos_de_aprendiz(self, documento_aprendiz):
        return [
            inscripcion.get_curso() for inscripcion in self.listar()
            if inscripcion.get_aprendiz().get_documento() == documento_aprendiz
        ]

    def listar_aprendices_de_curso(self, codigo_curso):
        return [
            inscripcion.get_aprendiz() for inscripcion in self.listar()
            if inscripcion.get_curso().get_codigo() == codigo_curso
        ]
