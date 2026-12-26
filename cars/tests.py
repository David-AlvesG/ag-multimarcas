from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.test import TestCase
from django.urls import reverse

from cars.forms import CarModelForm
from cars.models import Brand, Car, CarInventory, InterestedContact


class CarTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(
            username='dono',
            password='senha-forte-123',
        )
        self.other_user = get_user_model().objects.create_user(
            username='outro',
            password='senha-forte-123',
        )
        self.staff = get_user_model().objects.create_user(
            username='administrador',
            password='senha-forte-123',
            is_staff=True,
        )
        self.brand = Brand.objects.create(name='Marca Teste')
        self.car = Car.objects.create(
            model='Modelo Teste',
            brand=self.brand,
            owner=self.owner,
            factory_year=2020,
            model_year=2021,
            plate='ABC1234',
            value=Decimal('50000.00'),
        )

    def test_catalog_search_finds_model(self):
        response = self.client.get(reverse('cars_list'), {'search': 'Modelo Teste'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Modelo Teste')

    def test_catalog_search_does_not_find_other_model(self):
        response = self.client.get(reverse('cars_list'), {'search': 'Modelo inexistente'})

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Modelo Teste')

    def test_form_rejects_value_below_minimum(self):
        form = CarModelForm(data={
            'model': 'Barato',
            'brand': self.brand.pk,
            'factory_year': 2020,
            'model_year': 2021,
            'plate': 'XYZ1234',
            'value': '10000',
            'bio': '',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('value', form.errors)

    def test_form_rejects_factory_year_before_1975(self):
        form = CarModelForm(data={
            'model': 'Antigo',
            'brand': self.brand.pk,
            'factory_year': 1974,
            'model_year': 1975,
            'plate': 'OLD1234',
            'value': '30000',
            'bio': '',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('factory_year', form.errors)

    def test_owner_can_update_car(self):
        self.client.force_login(self.owner)

        response = self.client.get(reverse('car_update', args=[self.car.pk]))

        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_update_car(self):
        self.client.force_login(self.other_user)

        response = self.client.get(reverse('car_update', args=[self.car.pk]))

        self.assertEqual(response.status_code, 403)

    def test_staff_can_update_car(self):
        self.client.force_login(self.staff)

        response = self.client.get(reverse('car_update', args=[self.car.pk]))

        self.assertEqual(response.status_code, 200)

    def test_owner_is_assigned_when_creating_car(self):
        self.client.force_login(self.owner)

        response = self.client.post(reverse('new_car'), {
            'model': 'Novo Modelo',
            'brand': self.brand.pk,
            'factory_year': 2024,
            'model_year': 2025,
            'plate': 'NEW1234',
            'value': '80000',
            'bio': 'Descrição própria.',
        })

        self.assertEqual(response.status_code, 302)
        created_car = Car.objects.get(model='Novo Modelo')
        self.assertEqual(created_car.owner, self.owner)

    def test_plate_is_not_rendered_in_public_detail(self):
        response = self.client.get(reverse('car_detail', args=[self.car.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.car.plate)

    def test_generate_bio_is_explicit_and_preserves_manual_bio(self):
        self.car.bio = 'Descrição escrita manualmente.'
        self.car.save(update_fields=['bio'])
        self.client.force_login(self.owner)

        with patch('cars.views.get_car_ai_bio') as ai_bio:
            response = self.client.post(reverse('generate_car_bio', args=[self.car.pk]))

        self.car.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        ai_bio.assert_not_called()
        self.assertEqual(self.car.bio, 'Descrição escrita manualmente.')

    def test_generate_bio_handles_ai_failure(self):
        self.car.bio = ''
        self.car.save(update_fields=['bio'])
        self.client.force_login(self.owner)

        with patch('cars.views.get_car_ai_bio', side_effect=RuntimeError('falha')):
            response = self.client.post(reverse('generate_car_bio', args=[self.car.pk]))

        self.car.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.car.bio)

    def test_create_car_without_value_records_zero_inventory_value(self):
        car = Car.objects.create(
            model='Sem preço',
            brand=self.brand,
            owner=self.owner,
        )

        inventory = CarInventory.objects.latest('created_at')
        self.assertEqual(inventory.cars_count, Car.objects.count())
        expected_value = Car.objects.aggregate(total=Sum('value'))['total'] or Decimal('0')
        self.assertEqual(inventory.cars_value, expected_value)
        car.delete()

    def test_delete_last_car_records_zero_inventory_value(self):
        Car.objects.all().delete()

        inventory = CarInventory.objects.latest('created_at')
        self.assertEqual(inventory.cars_count, 0)
        self.assertEqual(inventory.cars_value, Decimal('0'))

    def test_interested_contact_can_be_registered_publicly(self):
        response = self.client.post(reverse('register_interest', args=[self.car.pk]), {
            'name': 'Interessado',
            'phone': '11999999999',
            'email': 'interessado@example.com',
            'message': 'Gostaria de saber mais.',
        })

        self.assertEqual(response.status_code, 302)
        contact = InterestedContact.objects.get(car=self.car)
        self.assertEqual(contact.name, 'Interessado')

    def test_owner_can_update_car_status(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('update_car_status', args=[self.car.pk]),
            {'status': Car.Status.RESERVED},
        )

        self.car.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.car.status, Car.Status.RESERVED)

    def test_other_user_cannot_update_car_status(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse('update_car_status', args=[self.car.pk]),
            {'status': Car.Status.SOLD},
        )

        self.assertEqual(response.status_code, 403)
