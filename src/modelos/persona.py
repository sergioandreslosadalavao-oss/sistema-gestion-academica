from abc import ABC, abstractmethod


class Persona(ABC):
    def __init__(self, nombre, documento, edad, id=None):
        self.set_nombre(nombre)
        self.set_documento(documento)
        self.set_edad(edad)
        self.set_id(id)

    def get_id(self):
        return self.__id

    def set_id(self, id):
        if id is not None and (not isinstance(id, int) or isinstance(id, bool) or id <= 0):
            raise ValueError("El identificador debe ser un entero positivo o None.")
        self.__id = id

    def get_nombre(self):
        return self.__nombre

    def set_nombre(self, nombre):
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre no puede estar vacío.")
        self.__nombre = nombre.strip()

    def get_documento(self):
        return self.__documento

    def set_documento(self, documento):
        if not isinstance(documento, str) or not documento.strip():
            raise ValueError("El documento no puede estar vacío.")
        self.__documento = documento.strip()

    def get_edad(self):
        return self.__edad

    def set_edad(self, edad):
        if not isinstance(edad, int) or isinstance(edad, bool) or not 0 <= edad <= 120:
            raise ValueError("La edad debe ser un entero entre 0 y 120.")
        self.__edad = edad

    @abstractmethod
    def mostrar_informacion(self):
        pass

    @abstractmethod
    def obtener_rol(self):
        pass
