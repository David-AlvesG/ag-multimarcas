from decimal import Decimal

from django.contrib.auth.hashers import make_password
from django.db import migrations


DEMO_CARS = [
    ('Civic', 'Honda', 2022, 2023, 'CIV2D22', '124900.00', 'Sedan confiável, completo e com excelente conforto para o dia a dia.'),
    ('T-Cross', 'Volkswagen', 2023, 2024, 'TCR3A23', '139900.00', 'SUV compacto com bom espaço interno, tecnologia e versatilidade.'),
    ('Corolla', 'Toyota', 2021, 2022, 'COR1L21', '149900.00', 'Sedan reconhecido pela confiabilidade, conforto e consumo equilibrado.'),
    ('Onix', 'Chevrolet', 2022, 2023, 'ONX2C22', '79900.00', 'Hatch moderno, econômico e adequado para uso urbano.'),
    ('320i', 'BMW', 2020, 2021, 'BMW3I20', '189900.00', 'Sedan esportivo com acabamento premium e motorização responsiva.'),
    ('Compass', 'Jeep', 2023, 2024, 'CMP3S23', '179900.00', 'SUV robusto, confortável e preparado para diferentes tipos de viagem.'),
]


def populate_demo(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Brand = apps.get_model('cars', 'Brand')
    Car = apps.get_model('cars', 'Car')

    owner, _ = User.objects.get_or_create(
        username='demo',
        defaults={'email': 'demo@agmultimarcas.local'},
    )
    owner.password = make_password('demo123')
    owner.save()

    for model, brand_name, factory_year, model_year, plate, value, bio in DEMO_CARS:
        brand, _ = Brand.objects.get_or_create(name=brand_name)
        Car.objects.get_or_create(
            model=model,
            brand=brand,
            defaults={
                'owner_id': owner.pk,
                'factory_year': factory_year,
                'model_year': model_year,
                'plate': plate,
                'value': Decimal(value),
                'bio': bio,
            },
        )


def remove_demo(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Car = apps.get_model('cars', 'Car')
    Car.objects.filter(model__in=[item[0] for item in DEMO_CARS], plate__in=[item[4] for item in DEMO_CARS]).delete()
    User.objects.filter(username='demo', email='demo@agmultimarcas.local').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('cars', '0008_popular_brands'),
    ]

    operations = [
        migrations.RunPython(populate_demo, remove_demo),
    ]
