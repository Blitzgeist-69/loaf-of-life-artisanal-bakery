from datetime import time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from checkout.models import Order, OrderLineItem
from collections_app.models import CollectionSlot
from products.models import ProductVariant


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
