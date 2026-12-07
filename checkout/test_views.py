import json
from datetime import time, timedelta
from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from collections_app.models import CollectionSlot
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


class CheckoutSlotTests(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.slot = self.future_slot()

    def future_slot(self, start=time(12, 0), end=time(14, 0), **extra):
        """A slot 5 or 6 days ahead, never on a Sunday."""
        day = timezone.localdate() + timedelta(days=5)
        if day.weekday() == 6:
            day += timedelta(days=1)
        return CollectionSlot.objects.create(
            date=day, start_time=start, end_time=end, **extra)

    def set_bag(self, bag):
        session = self.client.session
        session['bag'] = bag
        session.save()

    def cache(self, slot_id):
        return self.client.post(reverse('cache_checkout_data'), {
            'client_secret': 'pi_test123_secret_abc',
            'save_info': 'false',
            'collection_slot': slot_id,
        })

    @patch('checkout.views.stripe.PaymentIntent.modify')
    def test_open_slot_is_sent_to_stripe(self, mock_modify):
        self.set_bag({'4|0|': 1})
        response = self.cache(self.slot.id)
        self.assertEqual(response.status_code, 200)
        metadata = mock_modify.call_args.kwargs['metadata']
        self.assertEqual(metadata['slot'], str(self.slot.id))

    @patch('checkout.views.stripe.PaymentIntent.modify')
    def test_full_slot_is_refused_before_payment(self, mock_modify):
        full = self.future_slot(time(14, 0), time(16, 0), capacity=1)
        Order.objects.create(
            full_name='Other Customer', email='other@example.com',
            phone_number='07700900001', collection_slot=full)
        self.set_bag({'4|0|': 1})
        response = self.cache(full.id)
        self.assertEqual(response.status_code, 400)
        mock_modify.assert_not_called()

    @patch('checkout.views.stripe.PaymentIntent.modify')
    def test_slot_too_soon_for_a_cake_is_refused(self, mock_modify):
        tomorrow = CollectionSlot.objects.create(
            date=timezone.localdate() + timedelta(days=1),
            start_time=time(8, 0), end_time=time(10, 0))
        self.set_bag({'13|0|': 1})
        response = self.cache(tomorrow.id)
        self.assertEqual(response.status_code, 400)
        mock_modify.assert_not_called()

    @patch('checkout.views.stripe.PaymentIntent.modify')
    def test_no_slot_chosen_is_refused(self, mock_modify):
        self.set_bag({'4|0|': 1})
        response = self.cache('')
        self.assertEqual(response.status_code, 400)
        mock_modify.assert_not_called()

    def test_order_is_saved_with_its_slot(self):
        self.set_bag({'4|0|': 1})
        self.client.post(reverse('checkout'), {
            'full_name': 'Test Customer',
            'email': 'test@example.com',
            'phone_number': '07700900000',
            'client_secret': 'pi_test123_secret_abc',
            'collection_slot': self.slot.id,
        })
        order = Order.objects.get()
        self.assertEqual(order.collection_slot, self.slot)

    @patch('checkout.views.stripe.PaymentIntent.create')
    def test_checkout_page_lists_slots_without_sundays(self, mock_create):
        mock_create.return_value.client_secret = 'pi_new_secret_xyz'
        self.set_bag({'4|0|': 1})
        response = self.client.get(reverse('checkout'))
        slots = response.context['slots']
        self.assertIn(self.slot, slots)
        self.assertFalse(any(s.date.weekday() == 6 for s in slots))
