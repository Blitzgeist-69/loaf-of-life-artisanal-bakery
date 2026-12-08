from datetime import date, datetime, time, timezone as dt_timezone

from django.test import TestCase
from django.utils import timezone

from collections_app.models import CollectionSlot
from products.models import ProductVariant
from .models import Order, OrderLineItem


def uk_time(year, month, day, hour, minute=0):
    """A UK date and time."""
    return timezone.make_aware(datetime(year, month, day, hour, minute))


class ChangeCutoffTests(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def make_order(self, slot_date, variant_ids, status='paid'):
        slot = CollectionSlot.objects.create(
            date=slot_date, start_time=time(12, 0), end_time=time(14, 0))
        order = Order.objects.create(
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
            collection_slot=slot,
            status=status,
        )
        for variant_id in variant_ids:
            OrderLineItem.objects.create(
                order=order,
                variant=ProductVariant.objects.get(pk=variant_id),
                quantity=1,
            )
        return order

    def test_bread_order_cutoff_is_6pm_the_day_before(self):
        order = self.make_order(date(2026, 12, 9), [4])
        self.assertEqual(order.change_cutoff(), uk_time(2026, 12, 8, 18))

    def test_bread_order_can_change_at_5pm_but_not_7pm_day_before(self):
        order = self.make_order(date(2026, 12, 9), [4])
        self.assertTrue(order.can_be_changed(now=uk_time(2026, 12, 8, 17)))
        self.assertFalse(order.can_be_changed(now=uk_time(2026, 12, 8, 19)))

    def test_cake_order_cutoff_is_6pm_two_days_before(self):
        order = self.make_order(date(2026, 12, 10), [13])
        self.assertEqual(order.change_cutoff(), uk_time(2026, 12, 8, 18))
        self.assertTrue(order.can_be_changed(now=uk_time(2026, 12, 8, 17)))
        self.assertFalse(order.can_be_changed(now=uk_time(2026, 12, 8, 19)))

    def test_mixed_order_uses_the_cake_cutoff(self):
        order = self.make_order(date(2026, 12, 10), [4, 13])
        self.assertEqual(order.change_cutoff(), uk_time(2026, 12, 8, 18))

    def test_cutoff_is_6pm_uk_time_either_side_of_clock_change(self):
        # UK clocks go forward at 1am on Sunday 29 March 2026
        summer = self.make_order(date(2026, 3, 30), [4])
        self.assertEqual(
            summer.change_cutoff(),
            datetime(2026, 3, 29, 17, 0, tzinfo=dt_timezone.utc))
        winter = self.make_order(date(2026, 12, 9), [4])
        self.assertEqual(
            winter.change_cutoff(),
            datetime(2026, 12, 8, 18, 0, tzinfo=dt_timezone.utc))

    def test_cancelled_order_cannot_be_changed(self):
        order = self.make_order(date(2026, 12, 9), [4], status='cancelled')
        self.assertFalse(order.can_be_changed(now=uk_time(2026, 12, 1, 9)))

    def test_order_without_a_slot_cannot_be_changed(self):
        order = Order.objects.create(
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
        )
        self.assertIsNone(order.change_cutoff())
        self.assertFalse(order.can_be_changed())
