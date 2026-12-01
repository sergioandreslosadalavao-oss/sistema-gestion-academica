from abc import ABC, abstractmethod


class IBuscablePorDocumento(ABC):
    @abstractmethod
    def buscar_por_documento(self, documento):
        pass


class IBuscablePorCodigo(ABC):
    @abstractmethod
    def buscar_por_codigo(self, codigo):
        pass
