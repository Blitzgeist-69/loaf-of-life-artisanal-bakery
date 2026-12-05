from decimal import Decimal

from django.contrib.messages import get_messages
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .contexts import bag_contents

# Fixture ids used below (from products/fixtures):
# product 2 = Traditional Sourdough: variant 4 Full loaf £5.00
# product 3 = Cottage Loaf: variant 6 Full loaf £4.20
# product 4 = Wholemeal Farmhouse: variant 8 Full loaf £4.20
# product 7 = Victoria Sponge: variant 13 6 inch £24.00
# product 8 = Coffee and Walnut: variant 15 6 inch £27.00


class BagTestCase(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def add(self, product_id, variant_id, quantity=1, **extra):
        data = {
            'variant': variant_id,
            'quantity': quantity,
            'redirect_url': '/bag/',
        }
        data.update(extra)
        url = reverse('add_to_bag', args=[product_id])
        return self.client.post(url, data)

    def bag(self):
        return self.client.session.get('bag', {})

    def totals_for(self, bag):
        request = RequestFactory().get('/')
        request.session = {'bag': bag}
        return bag_contents(request)

    def message_texts(self, response):
        return [str(m) for m in get_messages(response.wsgi_request)]

    def assert_limit_message(self, response):
        texts = self.message_texts(response)
        self.assertTrue(
            any('For larger or event orders' in text for text in texts))


class AddBreadTests(BagTestCase):

    def test_adding_bread_creates_a_line_for_that_size(self):
        self.add(2, 4, quantity=2, sliced='yes')
        self.assertEqual(self.bag(), {'4|1|': 2})

    def test_sliced_and_unsliced_are_separate_lines(self):
        self.add(2, 4, sliced='yes')
        self.add(2, 4)
        self.assertEqual(self.bag(), {'4|1|': 1, '4|0|': 1})

    def test_adding_the_same_line_again_adds_to_its_quantity(self):
        self.add(2, 4)
        self.add(2, 4, quantity=2)
        self.assertEqual(self.bag(), {'4|0|': 3})

    def test_size_from_another_product_is_refused(self):
        response = self.add(3, 4)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.bag(), {})

    def test_bread_ignores_an_iced_message(self):
        self.add(2, 4, iced_message='Hello')
        self.assertEqual(self.bag(), {'4|0|': 1})

    def test_price_comes_from_the_size_not_the_page(self):
        self.add(2, 4, quantity=2, price='0.01')
        totals = self.totals_for(self.bag())
        self.assertEqual(totals['total'], Decimal('10.00'))
        self.assertEqual(totals['product_count'], 2)
