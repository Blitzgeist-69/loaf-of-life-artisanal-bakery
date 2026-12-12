from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import DiscountCode

# Fixture variants used below:
# 4 = Traditional Sourdough Full loaf £5.00
# 13 = Victoria Sponge 6 inch £24.00 (+ £2.00 with a message)


class DiscountTestCase(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.customer = User.objects.create_user(
            'customer', 'customer@example.com', 'testpass123')
        self.other = User.objects.create_user(
            'other', 'other@example.com', 'testpass123')

    def login(self, user):
        self.client.login(username=user.username, password='testpass123')

    def give_code(self, user, code='WELCOME-ABC123', used=False):
        return DiscountCode.objects.create(
            user_profile=user.userprofile, code=code, used=used)


class DiscountCodeModelTests(DiscountTestCase):

    def test_str_shows_code_percent_and_customer(self):
        discount_code = self.give_code(self.customer)
        self.assertEqual(
            str(discount_code), 'WELCOME-ABC123 (10% for customer)')

    def test_new_codes_are_10_percent_and_unused(self):
        discount_code = self.give_code(self.customer)
        self.assertEqual(discount_code.percent, 10)
        self.assertFalse(discount_code.used)

    def test_codes_must_be_unique(self):
        self.give_code(self.customer)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.give_code(self.other)

    def test_one_code_per_customer(self):
        self.give_code(self.customer)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.give_code(self.customer, code='WELCOME-XYZ789')
