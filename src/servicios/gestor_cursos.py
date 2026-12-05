from ..interfaces.i_buscable import IBuscablePorCodigo
from ..interfaces.i_gestionable import IGestionable
from ..modelos.curso import Curso
from ..modelos.modalidad import Modalidad, FormacionComplementaria, FormacionTitulada


class GestorCursos(IGestionable, IBuscablePorCodigo):
    def __init__(self, repositorio):
        self.__repositorio = repositorio
        self.__modalidades = {}
        self.registrar_modalidad(FormacionTitulada())
        self.registrar_modalidad(FormacionComplementaria())

    def registrar_modalidad(self, modalidad):
        if not isinstance(modalidad, Modalidad):
            raise TypeError("La modalidad debe ser una instancia de Modalidad.")
        self.__modalidades[modalidad.obtener_nombre()] = modalidad

    def obtener_modalidades(self):
        return list(self.__modalidades.values())

    def obtener_modalidad(self, nombre):
        if nombre not in self.__modalidades:
            raise ValueError(f"Modalidad desconocida: {nombre}.")
        return self.__modalidades[nombre]

    def crear_curso(self, codigo, nombre, descripcion, duracion_horas, nombre_modalidad):
        modalidad = self.obtener_modalidad(nombre_modalidad)
        return Curso(codigo, nombre, descripcion, duracion_horas, modalidad)

    def registrar(self, curso):
        if not isinstance(curso, Curso):
            raise TypeError("Solo se pueden registrar objetos Curso.")
        if self.__repositorio.existe("get_codigo", curso.get_codigo()):
            raise ValueError("Ya existe un curso con ese código.")
        self.__repositorio.guardar(curso)

    def listar(self):
        return self.__repositorio.listar()

    def buscar_por_codigo(self, codigo):
        return self.__repositorio.buscar("get_codigo", codigo)

    def asignar_profesor(self, codigo_curso, profesor):
        cursos = self.buscar_por_codigo(codigo_curso)
        if not cursos:
            raise ValueError("No existe un curso con ese código.")
        cursos[0].asignar_profesor(profesor)
        self.__repositorio.guardar(cursos[0])

    def listar_por_profesor(self, codigo_profesor):
        return [
            curso for curso in self.listar()
            if curso.get_profesor() is not None
            and curso.get_profesor().get_codigo() == codigo_profesor
        ]
