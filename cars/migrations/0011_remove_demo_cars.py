from django.db import migrations


DEMO_MODELS = ['Civic', 'T-Cross', 'Corolla', 'Onix', '320i', 'Compass']
DEMO_PLATES = ['CIV2D22', 'TCR3A23', 'COR1L21', 'ONX2C22', 'BMW3I20', 'CMP3S23']


def remove_demo_cars(apps, schema_editor):
    Car = apps.get_model('cars', 'Car')
    User = apps.get_model('auth', 'User')

    Car.objects.filter(model__in=DEMO_MODELS, plate__in=DEMO_PLATES).delete()
    User.objects.filter(username='demo', email='demo@agmultimarcas.local').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('cars', '0010_car_status_interestedcontact'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(remove_demo_cars, migrations.RunPython.noop),
    ]
