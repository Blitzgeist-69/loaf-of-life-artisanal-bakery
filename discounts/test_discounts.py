from allauth.account.models import EmailAddress
from allauth.account.signals import email_confirmed
from django.core import mail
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


class WelcomeCodeTests(DiscountTestCase):

    def confirm_email(self, user):
        email_address = EmailAddress.objects.create(
            user=user, email=user.email, verified=True, primary=True)
        email_confirmed.send(
            sender=EmailAddress, request=None, email_address=email_address)

    def test_confirming_email_creates_a_welcome_code(self):
        self.confirm_email(self.customer)
        discount_code = DiscountCode.objects.get(
            user_profile__user=self.customer)
        self.assertTrue(discount_code.code.startswith('WELCOME-'))

    def test_welcome_email_contains_the_code(self):
        self.confirm_email(self.customer)
        discount_code = DiscountCode.objects.get()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['customer@example.com'])
        self.assertIn(discount_code.code, mail.outbox[0].body)

    def test_confirming_again_does_not_create_a_second_code(self):
        self.confirm_email(self.customer)
        email_address = EmailAddress.objects.get(user=self.customer)
        email_confirmed.send(
            sender=EmailAddress, request=None, email_address=email_address)
        self.assertEqual(DiscountCode.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_each_customer_gets_a_different_code(self):
        self.confirm_email(self.customer)
        self.confirm_email(self.other)
        codes = DiscountCode.objects.values_list('code', flat=True)
        self.assertEqual(len(set(codes)), 2)
