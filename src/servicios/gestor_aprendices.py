from ..interfaces.i_buscable import IBuscablePorDocumento
from ..interfaces.i_gestionable import IGestionable
from ..modelos.aprendiz import Aprendiz


class GestorAprendices(IGestionable, IBuscablePorDocumento):
    def __init__(self, repositorio):
        self.__repositorio = repositorio

    def registrar(self, aprendiz):
        if not isinstance(aprendiz, Aprendiz):
            raise TypeError("Solo se pueden registrar objetos Aprendiz.")
        if self.__repositorio.existe("get_documento", aprendiz.get_documento()):
            raise ValueError("Ya existe un aprendiz con ese documento.")
        self.__repositorio.guardar(aprendiz)

    def listar(self):
        return self.__repositorio.listar()

    def buscar_por_documento(self, documento):
        return self.__repositorio.buscar("get_documento", documento)
