from .persona import Persona


class Aprendiz(Persona):
    def __init__(self, nombre, documento, edad, contacto, id=None):
        super().__init__(nombre, documento, edad, id)
        self.set_contacto(contacto)

    def __validar_texto(self, valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{campo} no puede estar vacío.")
        return valor.strip()

    def get_contacto(self):
        return dict(self.__contacto)

    def set_contacto(self, contacto):
        if not isinstance(contacto, dict):
            raise ValueError("El contacto debe ser un diccionario.")
        self.__contacto = {
            "telefono": self.__validar_texto(contacto.get("telefono", ""), "El teléfono"),
            "email": self.__validar_texto(contacto.get("email", ""), "El correo"),
            "direccion": self.__validar_texto(contacto.get("direccion", ""), "La dirección"),
        }

    def mostrar_informacion(self):
        contacto = self.get_contacto()
        return (
            f"[APRENDIZ] {self.get_nombre()} | Documento: {self.get_documento()} | "
            f"Teléfono: {contacto['telefono']} | Correo: {contacto['email']} | "
            f"Dirección: {contacto['direccion']}"
        )

    def obtener_rol(self):
        return "Aprendiz"
