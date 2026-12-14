from datetime import time, timedelta
from unittest.mock import patch

import stripe

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.core import mail

from checkout.models import Order, OrderLineItem
from collections_app.models import CollectionSlot
from products.models import ProductVariant
from discounts.models import DiscountCode


class OrderTestCase(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.user = User.objects.create_user(
            'baker', 'baker@example.com', 'testpass123')
        self.client.login(username='baker', password='testpass123')
        self.slot = self.make_slot(6)
        self.new_slot = self.make_slot(8)
        self.order = self.make_order(self.slot)

    def make_slot(self, days_ahead, start=time(12, 0), end=time(14, 0)):
        """A slot this many days ahead, moved to Monday if on a Sunday."""
        day = timezone.localdate() + timedelta(days=days_ahead)
        if day.weekday() == 6:
            day += timedelta(days=1)
        return CollectionSlot.objects.create(
            date=day, start_time=start, end_time=end)

    def make_past_cutoff_slot(self):
        """A slot today, so its cutoff (6pm yesterday) has passed."""
        return CollectionSlot.objects.create(
            date=timezone.localdate(), start_time=time(16, 0),
            end_time=time(17, 0))

    def make_order(self, slot, user=None):
        owner = user or self.user
        order = Order.objects.create(
            user_profile=owner.userprofile,
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
            collection_slot=slot,
            stripe_pid='pi_test123',
        )
        OrderLineItem.objects.create(
            order=order, variant=ProductVariant.objects.get(pk=4),
            quantity=1)
        return order

    def make_other_users_order(self):
        other = User.objects.create_user(
            'other', 'other@example.com', 'testpass123')
        return self.make_order(
            self.make_slot(6, time(14, 0), time(16, 0)), user=other)


class ChangeSlotTests(OrderTestCase):

    def change(self, order, slot_id):
        url = reverse('change_slot', args=[order.order_number])
        return self.client.post(url, {'collection_slot': slot_id})

    def test_slot_can_be_changed_before_the_cutoff(self):
        self.change(self.order, self.new_slot.id)
        self.order.refresh_from_db()
        self.assertEqual(self.order.collection_slot, self.new_slot)

    def test_slot_cannot_be_changed_after_the_cutoff(self):
        late_order = self.make_order(self.make_past_cutoff_slot())
        self.change(late_order, self.new_slot.id)
        late_order.refresh_from_db()
        self.assertNotEqual(late_order.collection_slot, self.new_slot)

    def test_full_slot_cannot_be_chosen(self):
        full = self.make_slot(8, time(14, 0), time(16, 0))
        full.capacity = 1
        full.save()
        self.make_order(full)
        self.change(self.order, full.id)
        self.order.refresh_from_db()
        self.assertEqual(self.order.collection_slot, self.slot)

    def test_another_users_order_cannot_be_changed(self):
        other_order = self.make_other_users_order()
        response = self.change(other_order, self.new_slot.id)
        self.assertEqual(response.status_code, 404)


class CancelOrderTests(OrderTestCase):

    def cancel(self, order):
        url = reverse('cancel_order', args=[order.order_number])
        return self.client.post(url)

    @patch('profiles.views.stripe.Refund.create')
    def test_cancel_before_cutoff_refunds_and_cancels(self, mock_refund):
        self.cancel(self.order)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'cancelled')
        mock_refund.assert_called_once_with(payment_intent='pi_test123')

    @patch('profiles.views.stripe.Refund.create')
    def test_cancel_after_cutoff_is_refused(self, mock_refund):
        late_order = self.make_order(self.make_past_cutoff_slot())
        self.cancel(late_order)
        late_order.refresh_from_db()
        self.assertEqual(late_order.status, 'paid')
        mock_refund.assert_not_called()

    @patch('profiles.views.stripe.Refund.create')
    def test_failed_refund_leaves_the_order_paid(self, mock_refund):
        mock_refund.side_effect = stripe.error.StripeError('Refund failed')
        self.cancel(self.order)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'paid')

    @patch('profiles.views.stripe.Refund.create')
    def test_cancelling_frees_the_place_in_the_slot(self, mock_refund):
        self.slot.capacity = 1
        self.slot.save()
        self.assertTrue(self.slot.is_full())
        self.cancel(self.order)
        self.assertFalse(self.slot.is_full())

    @patch('profiles.views.stripe.Refund.create')
    def test_another_users_order_cannot_be_cancelled(self, mock_refund):
        other_order = self.make_other_users_order()
        response = self.cancel(other_order)
        self.assertEqual(response.status_code, 404)
        mock_refund.assert_not_called()


class CancelWelcomeCodeTests(OrderTestCase):

    def setUp(self):
        super().setUp()
        self.discount_code = DiscountCode.objects.create(
            user_profile=self.user.userprofile, code='WELCOME-ABC123',
            used=True, used_at=timezone.now(), order=self.order)

    def cancel(self):
        url = reverse('cancel_order', args=[self.order.order_number])
        return self.client.post(url)

    @patch('profiles.views.stripe.Refund.create')
    def test_cancelling_gives_the_welcome_code_back(self, mock_refund):
        self.cancel()
        self.discount_code.refresh_from_db()
        self.assertFalse(self.discount_code.used)
        self.assertIsNone(self.discount_code.used_at)
        self.assertIsNone(self.discount_code.order)

    @patch('profiles.views.stripe.Refund.create')
    def test_failed_refund_keeps_the_code_used(self, mock_refund):
        mock_refund.side_effect = stripe.error.StripeError('Refund failed')
        self.cancel()
        self.discount_code.refresh_from_db()
        self.assertTrue(self.discount_code.used)


class CancelEmailTests(OrderTestCase):

    def cancel(self):
        url = reverse('cancel_order', args=[self.order.order_number])
        return self.client.post(url)

    @patch('profiles.views.stripe.Refund.create')
    def test_cancelling_emails_the_customer(self, mock_refund):
        self.cancel()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['test@example.com'])
        self.assertIn(self.order.order_number, mail.outbox[0].subject)
        self.assertIn('cancelled', mail.outbox[0].body)

    @patch('profiles.views.stripe.Refund.create')
    def test_failed_refund_sends_no_email(self, mock_refund):
        mock_refund.side_effect = stripe.error.StripeError('Refund failed')
        self.cancel()
        self.assertEqual(len(mail.outbox), 0)
