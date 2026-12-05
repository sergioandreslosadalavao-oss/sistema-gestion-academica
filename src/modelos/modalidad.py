from abc import ABC, abstractmethod


class Modalidad(ABC):
    @abstractmethod
    def obtener_nombre(self):
        pass

    @abstractmethod
    def obtener_reglas(self):
        pass


class FormacionTitulada(Modalidad):
    def obtener_nombre(self):
        return "titulada"

    def obtener_reglas(self):
        return "Formación titulada: período largo y culmina con un título."


class FormacionComplementaria(Modalidad):
    def obtener_nombre(self):
        return "complementaria"

    def obtener_reglas(self):
        return "Formación complementaria: duración corta y enfocada en una habilidad."


class ModalidadCatalogo(Modalidad):
    """Modalidad hidratada desde el catálogo persistido."""

    def __init__(self, nombre, reglas):
        self.__nombre = nombre
        self.__reglas = reglas

    def obtener_nombre(self):
        return self.__nombre

    def obtener_reglas(self):
        return self.__reglas
