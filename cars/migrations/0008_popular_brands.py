from django.db import migrations


POPULAR_BRANDS = [
    'Audi',
    'BMW',
    'BYD',
    'Chevrolet',
    'Chery',
    'Citroën',
    'Dodge',
    'Fiat',
    'Ford',
    'Honda',
    'Hyundai',
    'Jeep',
    'Kia',
    'Land Rover',
    'Mercedes-Benz',
    'Mini',
    'Mitsubishi',
    'Nissan',
    'Peugeot',
    'Porsche',
    'Ram',
    'Renault',
    'Subaru',
    'Suzuki',
    'Toyota',
    'Volkswagen',
    'Volvo',
]


def populate_brands(apps, schema_editor):
    Brand = apps.get_model('cars', 'Brand')
    for name in POPULAR_BRANDS:
        Brand.objects.get_or_create(name=name)


def remove_popular_brands(apps, schema_editor):
    Brand = apps.get_model('cars', 'Brand')
    Brand.objects.filter(name__in=POPULAR_BRANDS).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('cars', '0007_car_owner'),
    ]

    operations = [
        migrations.RunPython(populate_brands, remove_popular_brands),
    ]
