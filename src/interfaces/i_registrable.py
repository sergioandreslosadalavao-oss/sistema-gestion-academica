from abc import ABC, abstractmethod


class IRegistrable(ABC):
    @abstractmethod
    def registrar(self, entidad):
        pass
