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

class AddProductTests(StaffTestCase):

    def product_data(self, sizes):
        data = {
            'category': 1,
            'sku': 'BRD-OLIV',
            'name': 'Olive & Rosemary Loaf',
            'description': 'A soft loaf with olives and rosemary.',
            'allergens': 'Wheat (gluten)',
            'sizes-TOTAL_FORMS': str(len(sizes)),
            'sizes-INITIAL_FORMS': '0',
            'sizes-MIN_NUM_FORMS': '1',
            'sizes-MAX_NUM_FORMS': '1000',
        }
        for number, (size, price, sku) in enumerate(sizes):
            data[f'sizes-{number}-size_label'] = size
            data[f'sizes-{number}-price'] = price
            data[f'sizes-{number}-sku'] = sku
        return data

    def add(self, sizes):
        return self.client.post(
            reverse('add_product'), self.product_data(sizes))

    def new_product(self):
        return Product.objects.filter(name='Olive & Rosemary Loaf').first()

    def test_staff_can_add_a_product_with_two_sizes(self):
        self.login(self.staff)
        self.add([('Half loaf', '3.20', 'BRD-OLIV-HALF'),
                  ('Full loaf', '5.20', 'BRD-OLIV-FULL')])
        product = self.new_product()
        self.assertIsNotNone(product)
        self.assertEqual(product.variants.count(), 2)
        self.assertEqual(str(product.variants.first().price), '3.20')

    def test_product_without_a_size_is_refused(self):
        self.login(self.staff)
        self.add([])
        self.assertIsNone(self.new_product())

    def test_the_same_size_twice_is_refused(self):
        self.login(self.staff)
        self.add([('Full loaf', '5.20', 'BRD-OLIV-FULL'),
                  ('Full loaf', '5.40', 'BRD-OLIV-FULL2')])
        self.assertIsNone(self.new_product())

    def test_customer_cannot_add_a_product(self):
        self.login(self.customer)
        response = self.add([('Full loaf', '5.20', 'BRD-OLIV-FULL')])
        self.assertEqual(response.status_code, 403)
        self.assertIsNone(self.new_product())
