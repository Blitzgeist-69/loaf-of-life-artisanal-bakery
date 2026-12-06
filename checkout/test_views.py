import json
from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import Order


class CheckoutViewTests(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def set_bag(self, bag):
        session = self.client.session
        session['bag'] = bag
        session.save()

    def post_checkout(self, **changes):
        data = {
            'full_name': 'Test Customer',
            'email': 'test@example.com',
            'phone_number': '07700900000',
            'client_secret': 'pi_test123_secret_abc',
        }
        data.update(changes)
        return self.client.post(reverse('checkout'), data)

    def test_order_is_created_from_the_bag(self):
        self.set_bag({'4|1|': 2, '13|0|Happy Birthday': 1})
        response = self.post_checkout()
        order = Order.objects.get()
        self.assertRedirects(
            response,
            reverse('checkout_success', args=[order.order_number]),
            fetch_redirect_response=False,
        )
        self.assertEqual(order.lineitems.count(), 2)
        self.assertEqual(order.grand_total, Decimal('36.00'))
        self.assertEqual(order.stripe_pid, 'pi_test123')
        self.assertEqual(
            json.loads(order.original_bag),
            {'4|1|': 2, '13|0|Happy Birthday': 1},
        )

    def test_sliced_and_message_are_copied_to_the_lines(self):
        self.set_bag({'4|1|': 2, '13|0|Happy Birthday': 1})
        self.post_checkout()
        order = Order.objects.get()
        bread = order.lineitems.get(variant_id=4)
        cake = order.lineitems.get(variant_id=13)
        self.assertTrue(bread.sliced)
        self.assertEqual(cake.iced_message, 'Happy Birthday')

    @patch('checkout.views.stripe.PaymentIntent.create')
    def test_missing_phone_number_shows_the_form_again(self, mock_create):
        mock_create.return_value.client_secret = 'pi_new_secret_xyz'
        self.set_bag({'4|0|': 1})
        response = self.post_checkout(phone_number='')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)

    @patch('checkout.views.stripe.PaymentIntent.create')
    def test_stripe_is_asked_for_the_bag_total_in_pence(self, mock_create):
        mock_create.return_value.client_secret = 'pi_new_secret_xyz'
        self.set_bag({'4|1|': 2, '13|0|Happy Birthday': 1})
        response = self.client.get(reverse('checkout'))
        self.assertEqual(response.status_code, 200)
        mock_create.assert_called_once_with(amount=3600, currency='gbp')

    def test_empty_bag_redirects_to_products(self):
        response = self.client.get(reverse('checkout'))
        self.assertRedirects(
            response, reverse('products'), fetch_redirect_response=False)
