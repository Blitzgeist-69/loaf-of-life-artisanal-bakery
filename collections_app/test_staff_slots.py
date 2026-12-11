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
