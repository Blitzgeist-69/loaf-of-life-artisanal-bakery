from datetime import time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from collections_app.models import CollectionSlot
from .models import Order, OrderLineItem

# Fixture variants used below:
# 4 = Traditional Sourdough Full loaf, 13 = Victoria Sponge 6 inch


class StaffOrdersTestCase(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.staff = User.objects.create_user(
            'baker', 'baker@example.com', 'testpass123', is_staff=True)
        self.customer = User.objects.create_user(
            'customer', 'customer@example.com', 'testpass123')
        self.today = timezone.localdate()
        self.tomorrow = self.today + timedelta(days=1)
        self.morning = self.make_slot(self.today, 8, 10)
        self.lunchtime = self.make_slot(self.today, 12, 14)
        self.next_morning = self.make_slot(self.tomorrow, 8, 10)

    def make_slot(self, day, start, end):
        return CollectionSlot.objects.create(
            date=day, start_time=time(start), end_time=time(end))

    def make_order(self, slot, status='paid', variant_id=4, quantity=1):
        order = Order.objects.create(
            full_name='Test Customer', email='customer@example.com',
            phone_number='07700900000', collection_slot=slot,
            status=status)
        OrderLineItem.objects.create(
            order=order, variant_id=variant_id, quantity=quantity)
        return order

    def login(self, user):
        self.client.login(username=user.username, password='testpass123')

    def page(self, **params):
        return self.client.get(reverse('daily_orders'), params)


class DailyOrdersPageTests(StaffOrdersTestCase):

    def test_visitor_is_sent_to_log_in(self):
        response = self.page()
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('account_login'), response.url)

    def test_customer_is_refused(self):
        self.login(self.customer)
        self.assertEqual(self.page().status_code, 403)

    def test_staff_see_the_page(self):
        self.login(self.staff)
        response = self.page()
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'checkout/daily_orders.html')

    def test_shows_todays_orders_by_default(self):
        today_order = self.make_order(self.morning)
        self.make_order(self.next_morning)
        self.login(self.staff)
        self.assertEqual(list(self.page().context['orders']), [today_order])

    def test_cancelled_orders_are_left_out(self):
        self.make_order(self.morning, status='cancelled')
        self.login(self.staff)
        self.assertEqual(list(self.page().context['orders']), [])

    def test_orders_are_in_collection_time_order(self):
        later = self.make_order(self.lunchtime)
        earlier = self.make_order(self.morning)
        self.login(self.staff)
        self.assertEqual(
            list(self.page().context['orders']), [earlier, later])

    def test_another_day_can_be_chosen(self):
        self.make_order(self.morning)
        tomorrow_order = self.make_order(self.next_morning)
        self.login(self.staff)
        response = self.page(date=self.tomorrow.isoformat())
        self.assertEqual(list(response.context['orders']), [tomorrow_order])

    def test_a_bad_date_shows_today(self):
        self.login(self.staff)
        response = self.page(date='not-a-date')
        self.assertEqual(response.context['day'], self.today)

    def test_links_to_the_days_either_side(self):
        self.login(self.staff)
        context = self.page().context
        self.assertEqual(
            context['previous_day'], self.today - timedelta(days=1))
        self.assertEqual(context['next_day'], self.tomorrow)

    def test_baking_list_adds_up_each_item(self):
        self.make_order(self.morning, variant_id=4, quantity=2)
        self.make_order(self.lunchtime, variant_id=4, quantity=3)
        self.make_order(self.lunchtime, variant_id=13, quantity=1)
        self.login(self.staff)
        baking_list = self.page().context['baking_list']
        totals = {row['variant'].id: row['total'] for row in baking_list}
        self.assertEqual(totals, {4: 5, 13: 1})

    def test_baking_list_leaves_out_cancelled_orders(self):
        self.make_order(self.morning, quantity=2)
        self.make_order(self.morning, status='cancelled', quantity=5)
        self.login(self.staff)
        baking_list = self.page().context['baking_list']
        self.assertEqual([row['total'] for row in baking_list], [2])


class OrderStatusTests(StaffOrdersTestCase):

    def setUp(self):
        super().setUp()
        self.order = self.make_order(self.morning)

    def set_status(self, status):
        return self.client.post(
            reverse('update_order_status', args=[self.order.order_number]),
            {'status': status})

    def test_staff_can_mark_an_order_ready(self):
        self.login(self.staff)
        self.set_status('ready')
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'ready')

    def test_staff_can_mark_an_order_collected(self):
        self.login(self.staff)
        self.set_status('collected')
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'collected')

    def test_staff_cannot_cancel_here(self):
        self.login(self.staff)
        self.set_status('cancelled')
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'paid')

    def test_cancelled_order_cannot_be_changed(self):
        self.order.status = 'cancelled'
        self.order.save()
        self.login(self.staff)
        self.set_status('ready')
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'cancelled')

    def test_customer_cannot_change_status(self):
        self.login(self.customer)
        response = self.set_status('ready')
        self.assertEqual(response.status_code, 403)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'paid')

    def test_status_can_only_be_changed_by_post(self):
        self.login(self.staff)
        response = self.client.get(
            reverse('update_order_status', args=[self.order.order_number]))
        self.assertEqual(response.status_code, 405)

    def test_returns_to_that_days_orders(self):
        self.login(self.staff)
        response = self.set_status('ready')
        self.assertRedirects(
            response,
            f"{reverse('daily_orders')}?date={self.today.isoformat()}")
