from .modalidad import Modalidad
from .profesor import Profesor


class Curso:
    def __init__(self, codigo, nombre, descripcion, duracion_horas, modalidad, id=None):
        self.set_id(id)
        self.set_codigo(codigo)
        self.set_nombre(nombre)
        self.set_descripcion(descripcion)
        self.set_duracion_horas(duracion_horas)
        self.set_modalidad(modalidad)
        self.__profesor = None

    def __validar_texto(self, valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{campo} no puede estar vacío.")
        return valor.strip()

    def get_id(self):
        return self.__id

    def set_id(self, id):
        if id is not None and (not isinstance(id, int) or isinstance(id, bool) or id <= 0):
            raise ValueError("El identificador debe ser un entero positivo o None.")
        self.__id = id

    def get_codigo(self):
        return self.__codigo

    def set_codigo(self, codigo):
        self.__codigo = self.__validar_texto(codigo, "El código del curso")

    def get_nombre(self):
        return self.__nombre

    def set_nombre(self, nombre):
        self.__nombre = self.__validar_texto(nombre, "El nombre del curso")

    def get_descripcion(self):
        return self.__descripcion

    def set_descripcion(self, descripcion):
        self.__descripcion = self.__validar_texto(descripcion, "La descripción")

    def get_duracion_horas(self):
        return self.__duracion_horas

    def set_duracion_horas(self, duracion_horas):
        if not isinstance(duracion_horas, int) or isinstance(duracion_horas, bool) or duracion_horas <= 0:
            raise ValueError("La duración debe ser un entero mayor que cero.")
        self.__duracion_horas = duracion_horas

    def get_modalidad(self):
        return self.__modalidad.obtener_nombre()

    def get_reglas_modalidad(self):
        return self.__modalidad.obtener_reglas()

    def set_modalidad(self, modalidad):
        if not isinstance(modalidad, Modalidad):
            raise TypeError("La modalidad debe ser una instancia de Modalidad.")
        self.__modalidad = modalidad

    def get_profesor(self):
        return self.__profesor

    def asignar_profesor(self, profesor):
        if not isinstance(profesor, Profesor):
            raise TypeError("El responsable debe ser un objeto Profesor.")
        self.__profesor = profesor

    def mostrar_informacion(self):
        profesor = self.get_profesor().get_nombre() if self.get_profesor() else "Sin asignar"
        return (
            f"[CURSO] {self.get_codigo()} - {self.get_nombre()} | "
            f"Modalidad: {self.get_modalidad()} | Duración: {self.get_duracion_horas()} h | "
            f"Responsable: {profesor}"
        )
