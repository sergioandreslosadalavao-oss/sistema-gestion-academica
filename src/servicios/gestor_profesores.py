from ..interfaces.i_buscable import IBuscablePorCodigo, IBuscablePorDocumento
from ..interfaces.i_gestionable import IGestionable
from ..modelos.profesor import Profesor


class GestorProfesores(IGestionable, IBuscablePorDocumento, IBuscablePorCodigo):
    def __init__(self, repositorio):
        self.__repositorio = repositorio

    def registrar(self, profesor):
        if not isinstance(profesor, Profesor):
            raise TypeError("Solo se pueden registrar objetos Profesor.")
        if self.__repositorio.existe("get_codigo", profesor.get_codigo()):
            raise ValueError("Ya existe un profesor con ese código.")
        if self.__repositorio.existe("get_documento", profesor.get_documento()):
            raise ValueError("Ya existe un profesor con ese documento.")
        self.__repositorio.guardar(profesor)

    def listar(self):
        return self.__repositorio.listar()

    def buscar_por_documento(self, documento):
        return self.__repositorio.buscar("get_documento", documento)

    def buscar_por_codigo(self, codigo):
        return self.__repositorio.buscar("get_codigo", codigo)
