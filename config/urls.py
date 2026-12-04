"""Rutas del proyecto (la API se registra en academia.urls)."""

from django.urls import include, path

urlpatterns = [
    path("api/", include("academia.urls")),
]
