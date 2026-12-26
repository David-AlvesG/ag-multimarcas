from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountViewsTests(TestCase):
    def setUp(self):
        self.password = 'senha-forte-123'
        self.user = get_user_model().objects.create_user(
            username='usuario_teste',
            password=self.password,
        )

    def test_login_valid_credentials_redirects_to_catalog(self):
        response = self.client.post(
            reverse('login'),
            {'username': self.user.username, 'password': self.password},
        )

        self.assertRedirects(response, reverse('cars_list'), fetch_redirect_response=False)

    def test_login_invalid_credentials_does_not_authenticate(self):
        response = self.client.post(
            reverse('login'),
            {'username': self.user.username, 'password': 'senha-incorreta'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, 'Por favor, entre com um usuário')
        self.assertContains(response, 'senha corretos')

    def test_logout_requires_post(self):
        self.client.force_login(self.user)

        get_response = self.client.get(reverse('logout'))
        post_response = self.client.post(reverse('logout'))

        self.assertEqual(get_response.status_code, 405)
        self.assertRedirects(post_response, reverse('cars_list'), fetch_redirect_response=False)
