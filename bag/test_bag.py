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


class IcedMessageTests(BagTestCase):

    def test_cake_with_a_message_costs_two_pounds_more(self):
        self.add(7, 13, iced_message='Happy Birthday')
        totals = self.totals_for(self.bag())
        self.assertEqual(totals['total'], Decimal('26.00'))

    def test_cake_without_a_message_has_no_charge(self):
        self.add(7, 13, iced_message='   ')
        self.assertEqual(self.bag(), {'13|0|': 1})
        totals = self.totals_for(self.bag())
        self.assertEqual(totals['total'], Decimal('24.00'))

    def test_extra_spaces_are_removed_from_the_message(self):
        self.add(7, 13, iced_message='  Happy   Birthday  ')
        self.assertEqual(self.bag(), {'13|0|Happy Birthday': 1})

    def test_message_over_30_characters_is_refused(self):
        response = self.add(7, 13, iced_message='x' * 31)
        self.assertEqual(self.bag(), {})
        self.assertIn(
            'Iced messages can be up to 30 characters.',
            self.message_texts(response),
        )

    def test_message_of_exactly_30_characters_is_accepted(self):
        self.add(7, 13, iced_message='x' * 30)
        self.assertEqual(self.bag(), {'13|0|' + 'x' * 30: 1})

    def test_same_cake_with_two_messages_makes_two_lines(self):
        self.add(7, 13, iced_message='Happy Birthday Sam')
        self.add(7, 13, iced_message='Well done Priya')
        self.assertEqual(len(self.bag()), 2)

    def test_cakes_cannot_be_sliced(self):
        self.add(7, 13, sliced='yes')
        self.assertEqual(self.bag(), {'13|0|': 1})


class OrderLimitTests(BagTestCase):

    def test_seventh_of_one_item_is_refused(self):
        self.add(2, 4, quantity=6)
        response = self.add(2, 4)
        self.assertEqual(self.bag(), {'4|0|': 6})
        self.assert_limit_message(response)

    def test_third_cake_is_refused(self):
        self.add(7, 13, quantity=2)
        response = self.add(8, 15)
        self.assertEqual(self.bag(), {'13|0|': 2})
        self.assert_limit_message(response)

    def test_thirteenth_item_is_refused(self):
        self.add(2, 4, quantity=6)
        self.add(3, 6, quantity=6)
        response = self.add(4, 8)
        self.assertEqual(sum(self.bag().values()), 12)
        self.assert_limit_message(response)

    def test_quantity_below_one_is_refused(self):
        self.add(2, 4, quantity=0)
        self.assertEqual(self.bag(), {})


class AdjustAndRemoveTests(BagTestCase):

    def set_bag(self, bag):
        session = self.client.session
        session['bag'] = bag
        session.save()

    def adjust(self, line_key, quantity):
        return self.client.post(
            reverse('adjust_bag'),
            {'line_key': line_key, 'quantity': quantity},
        )

    def test_adjust_changes_the_quantity(self):
        self.set_bag({'4|0|': 1})
        self.adjust('4|0|', 3)
        self.assertEqual(self.bag(), {'4|0|': 3})

    def test_adjust_to_zero_removes_the_line(self):
        self.set_bag({'4|0|': 1, '13|0|': 1})
        self.adjust('4|0|', 0)
        self.assertEqual(self.bag(), {'13|0|': 1})

    def test_adjust_above_six_is_refused(self):
        self.set_bag({'4|0|': 2})
        response = self.adjust('4|0|', 7)
        self.assertEqual(self.bag(), {'4|0|': 2})
        self.assert_limit_message(response)

    def test_adjust_to_a_third_cake_is_refused(self):
        self.set_bag({'13|0|': 1, '15|0|': 1})
        response = self.adjust('15|0|', 2)
        self.assertEqual(self.bag(), {'13|0|': 1, '15|0|': 1})
        self.assert_limit_message(response)

    def test_remove_deletes_only_that_line(self):
        self.set_bag({'4|0|': 1, '13|0|Happy Birthday': 1})
        self.client.post(
            reverse('remove_from_bag'),
            {'line_key': '13|0|Happy Birthday'},
        )
        self.assertEqual(self.bag(), {'4|0|': 1})

    def test_bag_changes_must_be_posted(self):
        response = self.client.get(reverse('add_to_bag', args=[2]))
        self.assertEqual(response.status_code, 405)
