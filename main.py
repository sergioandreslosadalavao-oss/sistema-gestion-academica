from src.repositorios.repositorio_memoria import RepositorioMemoria
from src.servicios.generador_informes import GeneradorInformes
from src.servicios.gestion_academica import GestionAcademica
from src.servicios.gestor_aprendices import GestorAprendices
from src.servicios.gestor_calificaciones import GestorCalificaciones
from src.servicios.gestor_cursos import GestorCursos
from src.servicios.gestor_inscripciones import GestorInscripciones
from src.servicios.gestor_profesores import GestorProfesores
from src.ui.menu import Menu


def construir_sistema():
    repositorio_profesores = RepositorioMemoria()
    repositorio_aprendices = RepositorioMemoria()
    repositorio_cursos = RepositorioMemoria()
    repositorio_inscripciones = RepositorioMemoria()
    repositorio_calificaciones = RepositorioMemoria()

    gestor_profesores = GestorProfesores(repositorio_profesores)
    gestor_aprendices = GestorAprendices(repositorio_aprendices)
    gestor_cursos = GestorCursos(repositorio_cursos)
    gestor_inscripciones = GestorInscripciones(repositorio_inscripciones)
    gestor_calificaciones = GestorCalificaciones(repositorio_calificaciones)

    return GestionAcademica(
        gestor_profesores,
        gestor_aprendices,
        gestor_cursos,
        gestor_inscripciones,
        gestor_calificaciones,
        GeneradorInformes()
    )


def main():
    Menu(construir_sistema()).iniciar()


if __name__ == "__main__":
    main()
