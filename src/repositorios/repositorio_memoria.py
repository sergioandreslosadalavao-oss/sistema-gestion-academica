from ..interfaces.i_repositorio import IRepositorio


class RepositorioMemoria(IRepositorio):
    def __init__(self):
        self.__elementos = []

    def guardar(self, entidad):
        if any(elemento is entidad for elemento in self.__elementos):
            return
        self.__elementos.append(entidad)

    def eliminar(self, entidad_o_id):
        if isinstance(entidad_o_id, int):
            self.__elementos = [
                elemento for elemento in self.__elementos
                if elemento.get_id() != entidad_o_id
            ]
        else:
            self.__elementos = [
                elemento for elemento in self.__elementos
                if elemento is not entidad_o_id
            ]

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
