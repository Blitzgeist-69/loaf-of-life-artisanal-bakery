from decimal import Decimal

from django.test import TestCase

from products.models import ProductVariant
from .models import Order, OrderLineItem

# Fixture variants used below:
# 4 = Traditional Sourdough Full loaf £5.00
# 13 = Victoria Sponge 6 inch £24.00


class OrderModelTests(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.order = Order.objects.create(
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
        )

    def add_line(self, variant_id, quantity=1, **extra):
        return OrderLineItem.objects.create(
            order=self.order,
            variant=ProductVariant.objects.get(pk=variant_id),
            quantity=quantity,
            **extra,
        )

    def test_new_order_gets_an_order_number(self):
        self.assertEqual(len(self.order.order_number), 32)

    def test_new_order_status_is_paid(self):
        self.assertEqual(self.order.status, 'paid')

    def test_line_total_uses_the_variant_price(self):
        line = self.add_line(4, quantity=2, sliced=True)
        self.assertEqual(line.lineitem_total, Decimal('10.00'))
        self.assertEqual(line.message_charge, Decimal('0.00'))

    def test_iced_message_adds_two_pounds_per_cake(self):
        line = self.add_line(13, quantity=2, iced_message='Happy Birthday')
        self.assertEqual(line.message_charge, Decimal('2.00'))
        self.assertEqual(line.lineitem_total, Decimal('52.00'))

    def test_order_total_is_the_sum_of_its_lines(self):
        self.add_line(4, quantity=2)
        self.add_line(13, iced_message='Happy Birthday')
        self.order.refresh_from_db()
        self.assertEqual(self.order.order_total, Decimal('36.00'))
        self.assertEqual(self.order.grand_total, Decimal('36.00'))

    def test_order_has_no_delivery_or_address_fields(self):
        field_names = [field.name for field in Order._meta.get_fields()]
        for name in ['delivery_cost', 'street_address1', 'country']:
            self.assertNotIn(name, field_names)
