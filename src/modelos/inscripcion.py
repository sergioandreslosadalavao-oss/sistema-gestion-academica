import datetime

from .aprendiz import Aprendiz
from .curso import Curso


class Inscripcion:
    ESTADOS_VALIDOS = ("activo", "retirado", "completado")

    def __init__(self, aprendiz, curso, fecha=None, id=None):
        self.set_id(id)
        self.set_aprendiz(aprendiz)
        self.set_curso(curso)
        self.__fecha = fecha if fecha is not None else datetime.date.today()
        self.set_estado("activo")

    def get_id(self):
        return self.__id

    def set_id(self, id):
        if id is not None and (not isinstance(id, int) or isinstance(id, bool) or id <= 0):
            raise ValueError("El identificador debe ser un entero positivo o None.")
        self.__id = id

    def get_aprendiz(self):
        return self.__aprendiz

    def set_aprendiz(self, aprendiz):
        if not isinstance(aprendiz, Aprendiz):
            raise TypeError("La inscripción necesita un objeto Aprendiz.")
        self.__aprendiz = aprendiz

    def get_curso(self):
        return self.__curso

    def set_curso(self, curso):
        if not isinstance(curso, Curso):
            raise TypeError("La inscripción necesita un objeto Curso.")
        self.__curso = curso

    def get_fecha(self):
        return self.__fecha

    def get_estado(self):
        return self.__estado

    def set_estado(self, estado):
        if estado not in self.ESTADOS_VALIDOS:
            raise ValueError(f"Estado inválido. Use: {', '.join(self.ESTADOS_VALIDOS)}")
        self.__estado = estado

    def mostrar_informacion(self):
        return (
            f"[INSCRIPCIÓN] {self.get_aprendiz().get_nombre()} -> "
            f"{self.get_curso().get_codigo()} - {self.get_curso().get_nombre()} | "
            f"Fecha: {self.get_fecha()} | Estado: {self.get_estado()}"
        )
