from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from checkout.models import Order, OrderLineItem
from .models import Product, ProductVariant

# Fixture ids used below:
# product 2 = Sourdough (variant 3 = Half loaf, 4 = Full loaf)
# product 9 = Carrot Cake (variants 17 and 18)
# product 10 = Black Forest Gateau


class StaffTestCase(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.staff = User.objects.create_user(
            'baker', 'baker@example.com', 'testpass123', is_staff=True)
        self.customer = User.objects.create_user(
            'customer', 'customer@example.com', 'testpass123')

    def login(self, user):
        self.client.login(username=user.username, password='testpass123')

    def order(self, variant_id):
        """Put this size on a customer's order."""
        order = Order.objects.create(
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
        )
        OrderLineItem.objects.create(
            order=order,
            variant=ProductVariant.objects.get(pk=variant_id),
            quantity=1,
        )


class StaffAccessTests(StaffTestCase):

    def staff_urls(self):
        return [
            reverse('add_product'),
            reverse('edit_product', args=[2]),
        ]

    def test_visitor_is_sent_to_log_in(self):
        for url in self.staff_urls():
            response = self.client.get(url)
            self.assertTrue(
                response.url.startswith(reverse('account_login')), url)

    def test_customer_gets_403(self):
        self.login(self.customer)
        for url in self.staff_urls():
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_staff_who_are_not_superusers_can_open_them(self):
        self.login(self.staff)
        for url in self.staff_urls():
            self.assertEqual(self.client.get(url).status_code, 200, url)
