from .persona import Persona


class Profesor(Persona):
    def __init__(self, nombre, documento, edad, profesion, codigo, especialidad, id=None):
        super().__init__(nombre, documento, edad, id)
        self.set_profesion(profesion)
        self.set_codigo(codigo)
        self.set_especialidad(especialidad)

    def __validar_texto(self, valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{campo} no puede estar vacío.")
        return valor.strip()

    def get_profesion(self):
        return self.__profesion

    def set_profesion(self, profesion):
        self.__profesion = self.__validar_texto(profesion, "La profesión")

    def get_codigo(self):
        return self.__codigo

    def set_codigo(self, codigo):
        self.__codigo = self.__validar_texto(codigo, "El código")

    def get_especialidad(self):
        return self.__especialidad

    def set_especialidad(self, especialidad):
        self.__especialidad = self.__validar_texto(especialidad, "La especialidad")

    def mostrar_informacion(self):
        return (
            f"[PROFESOR] {self.get_nombre()} | Documento: {self.get_documento()} | "
            f"Código: {self.get_codigo()} | Profesión: {self.get_profesion()} | "
            f"Especialidad: {self.get_especialidad()}"
        )

    def obtener_rol(self):
        return "Profesor"
