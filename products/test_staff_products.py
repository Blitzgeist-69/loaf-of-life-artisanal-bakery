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


class EditProductTests(StaffTestCase):

    def edit_data(self, half_price='3.10', delete_half=False,
                  delete_full=False):
        product = Product.objects.get(pk=2)
        half = ProductVariant.objects.get(pk=3)
        full = ProductVariant.objects.get(pk=4)
        data = {
            'category': 1,
            'sku': product.sku or '',
            'name': product.name,
            'description': product.description,
            'allergens': product.allergens,
            'sizes-TOTAL_FORMS': '2',
            'sizes-INITIAL_FORMS': '2',
            'sizes-MIN_NUM_FORMS': '1',
            'sizes-MAX_NUM_FORMS': '1000',
            'sizes-0-id': '3',
            'sizes-0-size_label': half.size_label,
            'sizes-0-price': half_price,
            'sizes-0-sku': half.sku,
            'sizes-1-id': '4',
            'sizes-1-size_label': full.size_label,
            'sizes-1-price': str(full.price),
            'sizes-1-sku': full.sku,
        }
        if delete_half:
            data['sizes-0-DELETE'] = 'on'
        if delete_full:
            data['sizes-1-DELETE'] = 'on'
        return data

    def edit(self, **changes):
        url = reverse('edit_product', args=[2])
        return self.client.post(url, self.edit_data(**changes))

    def test_staff_can_change_a_size_price(self):
        self.login(self.staff)
        self.edit(half_price='3.40')
        self.assertEqual(
            str(ProductVariant.objects.get(pk=3).price), '3.40')

    def test_staff_can_remove_a_size_that_has_not_been_ordered(self):
        self.login(self.staff)
        self.edit(delete_half=True)
        self.assertFalse(ProductVariant.objects.filter(pk=3).exists())

    def test_a_size_that_has_been_ordered_cannot_be_removed(self):
        self.order(3)
        self.login(self.staff)
        self.edit(delete_half=True)
        self.assertTrue(ProductVariant.objects.filter(pk=3).exists())

    def test_removing_every_size_is_refused(self):
        self.login(self.staff)
        self.edit(delete_half=True, delete_full=True)
        self.assertEqual(ProductVariant.objects.filter(product=2).count(), 2)


class DeleteProductTests(StaffTestCase):

    def delete_url(self, product_id):
        return reverse('delete_product', args=[product_id])

    def test_delete_asks_for_confirmation_first(self):
        self.login(self.staff)
        response = self.client.get(self.delete_url(10))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Product.objects.filter(pk=10).exists())

    def test_staff_can_delete_a_product_never_ordered(self):
        self.login(self.staff)
        self.client.post(self.delete_url(10))
        self.assertFalse(Product.objects.filter(pk=10).exists())

    def test_a_product_that_has_been_ordered_cannot_be_deleted(self):
        self.order(17)
        self.login(self.staff)
        self.client.post(self.delete_url(9))
        self.assertTrue(Product.objects.filter(pk=9).exists())

    def test_customer_cannot_delete_a_product(self):
        self.login(self.customer)
        response = self.client.post(self.delete_url(10))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Product.objects.filter(pk=10).exists())
