from django.db import migrations

GENEROS = ["Acción", "RPG", "Aventura", "Carreras", "Estrategia"]
PLATAFORMAS = ["PC", "PS5", "Xbox", "Switch"]


def crear(apps, schema_editor):
    Genre = apps.get_model("store", "Genre")
    Platform = apps.get_model("store", "Platform")
    for n in GENEROS:
        Genre.objects.get_or_create(name=n)
    for n in PLATAFORMAS:
        Platform.objects.get_or_create(name=n)


class Migration(migrations.Migration):
    dependencies = [("store", "0001_initial")]
    operations = [migrations.RunPython(crear, migrations.RunPython.noop)]
