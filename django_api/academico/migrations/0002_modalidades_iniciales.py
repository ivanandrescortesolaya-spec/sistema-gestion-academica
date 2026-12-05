from django.db import migrations


MODALIDADES = {
    "titulada": "Formación orientada a la obtención de una titulación",
    "complementaria": "Formación orientada al fortalecimiento de competencias",
}


def cargar_modalidades(apps, schema_editor):
    modalidad = apps.get_model("academico", "Modalidad")
    for nombre, descripcion in MODALIDADES.items():
        modalidad.objects.using(schema_editor.connection.alias).get_or_create(
            nombre=nombre, defaults={"descripcion": descripcion}
        )


class Migration(migrations.Migration):
    dependencies = [("academico", "0001_initial")]
    operations = [migrations.RunPython(cargar_modalidades, migrations.RunPython.noop)]
