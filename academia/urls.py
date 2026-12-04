"""Rutas de la API REST bajo el prefijo /api/."""

from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.HealthView.as_view(), name="health"),
    path("profesores/", views.ProfesoresView.as_view(), name="profesores"),
    path(
        "profesores/<str:documento>/",
        views.ProfesorDetalleView.as_view(),
        name="profesor-detalle",
    ),
    path(
        "profesores/<str:documento>/cursos/",
        views.CursosDeProfesorView.as_view(),
        name="cursos-de-profesor",
    ),
    path("aprendices/", views.AprendicesView.as_view(), name="aprendices"),
    path(
        "aprendices/<str:documento>/",
        views.AprendizDetalleView.as_view(),
        name="aprendiz-detalle",
    ),
    path(
        "aprendices/<str:documento>/cursos/",
        views.CursosDeAprendizView.as_view(),
        name="cursos-de-aprendiz",
    ),
    path("cursos/", views.CursosView.as_view(), name="cursos"),
    path("cursos/<str:codigo>/", views.CursoDetalleView.as_view(), name="curso-detalle"),
    path(
        "cursos/<str:codigo>/aprendices/",
        views.AprendicesDeCursoView.as_view(),
        name="aprendices-de-curso",
    ),
    path(
        "cursos/<str:codigo>/profesor/",
        views.AsignarProfesorView.as_view(),
        name="asignar-profesor",
    ),
    path("modalidades/", views.ModalidadesView.as_view(), name="modalidades"),
    path("inscripciones/", views.InscripcionesView.as_view(), name="inscripciones"),
    path(
        "inscripciones/<str:documento>/<str:codigo>/",
        views.InscripcionDetalleView.as_view(),
        name="inscripcion-detalle",
    ),
    path("calificaciones/", views.CalificacionesView.as_view(), name="calificaciones"),
    path("rendimiento/", views.RendimientoView.as_view(), name="rendimiento"),
    path("informes/aprendiz/", views.InformeAprendizView.as_view(), name="informe-aprendiz"),
    path("informes/curso/", views.InformeCursoView.as_view(), name="informe-curso"),
    path("informes/general/", views.InformeGeneralView.as_view(), name="informe-general"),
]
