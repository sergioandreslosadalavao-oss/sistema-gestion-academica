from abc import ABC, abstractmethod

from .i_registrable import IRegistrable


class IListable(ABC):
    @abstractmethod
    def listar(self):
        pass


class IGestionable(IRegistrable, IListable):
    pass
