from datetime import date, time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from checkout.models import Order
from .models import CollectionSlot

# Fixed dates well in the future: Monday 7 June 2027 is a normal
# working day and Sunday 6 June 2027 is a day the bakery is closed.
MONDAY = date(2027, 6, 7)
SUNDAY = date(2027, 6, 6)


class StaffSlotTestCase(TestCase):

    def setUp(self):
        self.staff = User.objects.create_user(
            'baker', 'baker@example.com', 'testpass123', is_staff=True)
        self.customer = User.objects.create_user(
            'customer', 'customer@example.com', 'testpass123')
        self.slot = CollectionSlot.objects.create(
            date=MONDAY, start_time=time(8, 0), end_time=time(10, 0))

    def login(self, user):
        self.client.login(username=user.username, password='testpass123')

    def book(self, slot, status='paid'):
        Order.objects.create(
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
            collection_slot=slot,
            status=status,
        )


class StaffSlotAccessTests(StaffSlotTestCase):

    def staff_urls(self):
        return [
            reverse('slot_list'),
            reverse('edit_slot', args=[self.slot.id]),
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

    def test_staff_can_open_them(self):
        self.login(self.staff)
        for url in self.staff_urls():
            self.assertEqual(self.client.get(url).status_code, 200, url)


class AddAndEditSlotTests(StaffSlotTestCase):

    def post(self, url, day='2027-06-07', start='17:00', end='18:00',
             capacity='4', active=True):
        data = {
            'date': day,
            'start_time': start,
            'end_time': end,
            'capacity': capacity,
        }
        if active:
            data['is_active'] = 'on'
        return self.client.post(url, data)

    def add(self, **changes):
        return self.post(reverse('slot_list'), **changes)

    def edit(self, **changes):
        url = reverse('edit_slot', args=[self.slot.id])
        return self.post(url, start='08:00', end='10:00', **changes)

    def test_staff_can_add_a_slot(self):
        self.login(self.staff)
        self.add()
        self.assertTrue(CollectionSlot.objects.filter(
            date=MONDAY, start_time=time(17, 0)).exists())

    def test_sunday_slot_is_refused(self):
        self.login(self.staff)
        self.add(day='2027-06-06')
        self.assertFalse(CollectionSlot.objects.filter(date=SUNDAY).exists())

    def test_end_before_start_is_refused(self):
        self.login(self.staff)
        self.add(start='17:00', end='16:00')
        self.assertFalse(CollectionSlot.objects.filter(
            date=MONDAY, start_time=time(17, 0)).exists())

    def test_two_slots_cannot_start_at_the_same_time(self):
        self.login(self.staff)
        self.add(start='08:00', end='09:00')
        slots = CollectionSlot.objects.filter(
            date=MONDAY, start_time=time(8, 0))
        self.assertEqual(slots.count(), 1)
        self.assertEqual(slots.first().end_time, time(10, 0))

    def test_staff_can_change_the_capacity(self):
        self.login(self.staff)
        self.edit(capacity='6')
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.capacity, 6)

    def test_capacity_below_current_bookings_is_refused(self):
        self.book(self.slot)
        self.book(self.slot)
        self.login(self.staff)
        self.edit(capacity='1')
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.capacity, 4)

    def test_staff_can_deactivate_a_slot(self):
        self.login(self.staff)
        self.edit(active=False)
        self.slot.refresh_from_db()
        self.assertFalse(self.slot.is_active)


class DeleteSlotTests(StaffSlotTestCase):

    def delete_url(self):
        return reverse('delete_slot', args=[self.slot.id])

    def still_there(self):
        return CollectionSlot.objects.filter(pk=self.slot.id).exists()

    def test_delete_asks_for_confirmation_first(self):
        self.login(self.staff)
        response = self.client.get(self.delete_url())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.still_there())

    def test_staff_can_delete_a_slot_with_no_orders(self):
        self.login(self.staff)
        self.client.post(self.delete_url())
        self.assertFalse(self.still_there())

    def test_a_slot_with_orders_cannot_be_deleted(self):
        self.book(self.slot)
        self.login(self.staff)
        self.client.post(self.delete_url())
        self.assertTrue(self.still_there())

    def test_customer_cannot_delete_a_slot(self):
        self.login(self.customer)
        response = self.client.post(self.delete_url())
        self.assertEqual(response.status_code, 403)
        self.assertTrue(self.still_there())
