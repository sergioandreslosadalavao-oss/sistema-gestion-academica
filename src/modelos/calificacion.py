from .inscripcion import Inscripcion


class Calificacion:
    NOTA_MINIMA = 0.0
    NOTA_MAXIMA = 5.0
    NOTA_APROBACION = 3.0
    CANTIDAD_MINIMA_NOTAS = 3

    def __init__(self, inscripcion, notas=None, id=None):
        self.set_id(id)
        if not isinstance(inscripcion, Inscripcion):
            raise TypeError("Las calificaciones deben asociarse a una inscripción.")
        self.__inscripcion = inscripcion
        self.__notas = []
        if notas is not None:
            for nota in notas:
                self.agregar_nota(nota)

    def get_id(self):
        return self.__id

    def set_id(self, id):
        if id is not None and (not isinstance(id, int) or isinstance(id, bool) or id <= 0):
            raise ValueError("El identificador debe ser un entero positivo o None.")
        self.__id = id

    def get_inscripcion(self):
        return self.__inscripcion

    def get_aprendiz(self):
        return self.__inscripcion.get_aprendiz()

    def get_curso(self):
        return self.__inscripcion.get_curso()

    def get_notas(self):
        return list(self.__notas)

    def __validar_nota(self, nota):
        if not isinstance(nota, (int, float)) or isinstance(nota, bool):
            raise ValueError("La nota debe ser un número.")
        nota = float(nota)
        if not self.NOTA_MINIMA <= nota <= self.NOTA_MAXIMA:
            raise ValueError("La nota debe estar entre 0.0 y 5.0.")
        return nota

    def agregar_nota(self, nota):
        self.__notas.append(self.__validar_nota(nota))

    def modificar_nota(self, indice, nueva_nota):
        if not isinstance(indice, int) or not 0 <= indice < len(self.__notas):
            raise IndexError("El número de nota no existe.")
        self.__notas[indice] = self.__validar_nota(nueva_nota)

    def validar_cantidad_notas(self):
        if len(self.__notas) < self.CANTIDAD_MINIMA_NOTAS:
            raise ValueError(f"Se requieren al menos {self.CANTIDAD_MINIMA_NOTAS} notas.")

    def calcular_promedio(self):
        if not self.__notas:
            return 0.0
        return round(sum(self.__notas) / len(self.__notas), 2)

    def esta_aprobado(self):
        return self.calcular_promedio() >= self.NOTA_APROBACION

    def mostrar_resumen(self):
        resultado = "APROBADO" if self.esta_aprobado() else "REPROBADO"
        return f"Promedio: {self.calcular_promedio():.2f} | {resultado}"
