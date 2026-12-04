"""Carga el catálogo de modalidades del aplicativo original."""

from django.db import migrations

MODALIDADES = [
    (
        "titulada",
        "Formación titulada: período largo y culmina con un título.",
    ),
    (
        "complementaria",
        "Formación complementaria: duración corta y enfocada en una habilidad.",
    ),
]


def sembrar(apps, schema_editor):
    Modalidad = apps.get_model("academia", "Modalidad")
    for nombre, reglas in MODALIDADES:
        Modalidad.objects.get_or_create(nombre=nombre, defaults={"reglas": reglas})


def revertir(apps, schema_editor):
    Modalidad = apps.get_model("academia", "Modalidad")
    Modalidad.objects.filter(nombre__in=[nombre for nombre, _ in MODALIDADES]).delete()


class Migration(migrations.Migration):
    dependencies = [("academia", "0001_initial")]

    operations = [migrations.RunPython(sembrar, revertir)]
