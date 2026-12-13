from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class ErrorPageTests(TestCase):

    def test_missing_page_uses_the_404_page(self):
        response = self.client.get('/no-such-page/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_404_page_links_back_home(self):
        response = self.client.get('/no-such-page/')
        self.assertContains(
            response, f'href="{reverse("home")}"', status_code=404)

    def test_refused_page_uses_the_403_page(self):
        User.objects.create_user('customer', 'c@example.com', 'testpass123')
        self.client.login(username='customer', password='testpass123')
        response = self.client.get(reverse('daily_orders'))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, '403.html')
