from abc import ABC, abstractmethod


class IRepositorio(ABC):
    @abstractmethod
    def guardar(self, entidad):
        pass

    @abstractmethod
    def listar(self):
        pass

    @abstractmethod
    def buscar(self, nombre_metodo, valor):
        pass

    @abstractmethod
    def existe(self, nombre_metodo, valor):
        pass
