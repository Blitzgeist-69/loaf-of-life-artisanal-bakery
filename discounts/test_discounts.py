from unittest.mock import patch
from decimal import Decimal
from allauth.account.models import EmailAddress
from allauth.account.signals import email_confirmed
from django.core import mail
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from checkout.models import Order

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


class BagDiscountTests(DiscountTestCase):

    def setUp(self):
        super().setUp()
        self.discount_code = self.give_code(self.customer)

    def set_bag(self):
        """£10.00 of bread and a £26.00 cake: £36.00 in total."""
        session = self.client.session
        session['bag'] = {'4|0|': 2, '13|0|Happy Birthday': 1}
        session.save()

    def apply(self, code):
        return self.client.post(
            reverse('apply_discount'), {'discount_code': code})

    def bag_context(self):
        return self.client.get(reverse('view_bag')).context

    def test_own_code_takes_10_percent_off(self):
        self.login(self.customer)
        self.set_bag()
        self.apply('welcome-abc123')
        context = self.bag_context()
        self.assertEqual(context['discount'], Decimal('3.60'))
        self.assertEqual(context['grand_total'], Decimal('32.40'))

    def test_someone_elses_code_is_refused(self):
        self.login(self.other)
        self.set_bag()
        self.apply('WELCOME-ABC123')
        self.assertEqual(self.bag_context()['grand_total'], Decimal('36.00'))

    def test_used_code_is_refused(self):
        self.discount_code.used = True
        self.discount_code.save()
        self.login(self.customer)
        self.set_bag()
        self.apply('WELCOME-ABC123')
        self.assertEqual(self.bag_context()['grand_total'], Decimal('36.00'))

    def test_visitor_cannot_use_a_code(self):
        self.set_bag()
        self.apply('WELCOME-ABC123')
        self.assertNotIn('discount_code', self.client.session)

    def test_code_can_be_removed(self):
        self.login(self.customer)
        self.set_bag()
        self.apply('WELCOME-ABC123')
        self.client.post(reverse('remove_discount'))
        self.assertEqual(self.bag_context()['grand_total'], Decimal('36.00'))


class CheckoutDiscountTests(DiscountTestCase):

    def setUp(self):
        super().setUp()
        self.discount_code = self.give_code(self.customer)
        self.login(self.customer)
        session = self.client.session
        session['bag'] = {'4|0|': 2, '13|0|Happy Birthday': 1}
        session['discount_code'] = 'WELCOME-ABC123'
        session.save()

    def pay(self):
        return self.client.post(reverse('checkout'), {
            'full_name': 'Test Customer',
            'email': 'customer@example.com',
            'phone_number': '07700900000',
            'client_secret': 'pi_test123_secret_abc',
        })

    def test_order_gets_the_discount(self):
        self.pay()
        order = Order.objects.get()
        self.assertEqual(order.order_total, Decimal('36.00'))
        self.assertEqual(order.discount_amount, Decimal('3.60'))
        self.assertEqual(order.grand_total, Decimal('32.40'))

    def test_the_order_uses_up_the_code(self):
        self.pay()
        self.discount_code.refresh_from_db()
        self.assertTrue(self.discount_code.used)
        self.assertIsNotNone(self.discount_code.used_at)
        self.assertEqual(self.discount_code.order, Order.objects.get())

    @patch('checkout.views.stripe.PaymentIntent.create')
    def test_stripe_is_asked_for_the_discounted_total(self, mock_create):
        mock_create.return_value.client_secret = 'pi_new_secret_xyz'
        self.client.get(reverse('checkout'))
        mock_create.assert_called_once_with(amount=3240, currency='gbp')

    @patch('checkout.views.stripe.PaymentIntent.create')
    def test_opening_checkout_does_not_use_up_the_code(self, mock_create):
        mock_create.return_value.client_secret = 'pi_new_secret_xyz'
        self.client.get(reverse('checkout'))
        self.discount_code.refresh_from_db()
        self.assertFalse(self.discount_code.used)
