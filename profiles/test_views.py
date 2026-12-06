from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from checkout.models import Order


class ProfileViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            'baker', 'baker@example.com', 'testpass123')
        other = User.objects.create_user(
            'other', 'other@example.com', 'testpass123')
        self.other_order = Order.objects.create(
            user_profile=other.userprofile,
            full_name='Other Customer',
            email='other@example.com',
            phone_number='07700900001',
        )

    def test_profile_needs_login(self):
        response = self.client.get(reverse('profile'))
        self.assertRedirects(
            response,
            f"{reverse('account_login')}?next={reverse('profile')}",
            fetch_redirect_response=False,
        )

    def test_profile_form_has_no_address_fields(self):
        self.client.login(username='baker', password='testpass123')
        response = self.client.get(reverse('profile'))
        form = response.context['form']
        self.assertEqual(
            list(form.fields), ['default_full_name', 'default_phone_number'])

    def test_another_users_order_is_not_found(self):
        self.client.login(username='baker', password='testpass123')
        url = reverse('order_history', args=[self.other_order.order_number])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_own_order_can_be_viewed(self):
        self.client.login(username='other', password='testpass123')
        url = reverse('order_history', args=[self.other_order.order_number])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
