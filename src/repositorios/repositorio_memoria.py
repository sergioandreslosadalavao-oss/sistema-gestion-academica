from ..interfaces.i_repositorio import IRepositorio


class RepositorioMemoria(IRepositorio):
    def __init__(self):
        self.__elementos = []

    def guardar(self, entidad):
        self.__elementos.append(entidad)

    def listar(self):
        return list(self.__elementos)

    def buscar(self, nombre_metodo, valor):
        resultados = []
        for entidad in self.__elementos:
            metodo = getattr(entidad, nombre_metodo)
            if metodo() == valor:
                resultados.append(entidad)
        return resultados

    def existe(self, nombre_metodo, valor):
        return len(self.buscar(nombre_metodo, valor)) > 0
