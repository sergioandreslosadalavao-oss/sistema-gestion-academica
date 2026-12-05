from ..interfaces.i_gestionable import IGestionable
from ..modelos.calificacion import Calificacion


class GestorCalificaciones(IGestionable):
    def __init__(self, repositorio):
        self.__repositorio = repositorio

    def registrar(self, calificacion):
        if not isinstance(calificacion, Calificacion):
            raise TypeError("Solo se pueden registrar objetos Calificacion.")
        calificacion.validar_cantidad_notas()
        if self.buscar_por_inscripcion(calificacion.get_inscripcion()) is not None:
            raise ValueError("Ya hay calificaciones para esa inscripción. Use modificar_nota.")
        self.__repositorio.guardar(calificacion)

    def listar(self):
        return self.__repositorio.listar()

    def buscar_por_inscripcion(self, inscripcion):
        for calificacion in self.listar():
            if calificacion.get_inscripcion() is inscripcion:
                return calificacion
        return None

    def modificar_nota(self, inscripcion, indice, nueva_nota):
        calificacion = self.buscar_por_inscripcion(inscripcion)
        if calificacion is None:
            raise ValueError("No hay calificaciones registradas para esa inscripción.")
        calificacion.modificar_nota(indice, nueva_nota)
        return calificacion
