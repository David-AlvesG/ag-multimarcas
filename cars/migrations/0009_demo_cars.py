from django.db import migrations


def no_op(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ('cars', '0008_popular_brands'),
    ]

    operations = [
        migrations.RunPython(no_op, no_op),
    ]
