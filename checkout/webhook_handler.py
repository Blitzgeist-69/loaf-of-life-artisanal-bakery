# Adapted from Code Institute's Boutique Ado walkthrough

from django.http import HttpResponse
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

from .models import Order
from .utils import create_line_items
from profiles.models import UserProfile
from collections_app.slots import find_slot
from discounts.models import DiscountCode
from discounts.utils import apply_code_to_order

import stripe

import json
import time


class StripeWH_Handler:
    """Handle Stripe webhooks"""

    def __init__(self, request):
        self.request = request

    def _send_confirmation_email(self, order):
        """Send the customer a confirmation email"""
        subject = render_to_string(
            'checkout/confirmation_emails/confirmation_email_subject.txt',
            {'order': order}).strip()
        body = render_to_string(
            'checkout/confirmation_emails/confirmation_email_body.txt',
            {'order': order, 'contact_email': settings.DEFAULT_FROM_EMAIL})

        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [order.email]
        )

    def handle_event(self, event):
        """
        Handle a generic/unknown/unexpected webhook event
        """
        return HttpResponse(
            content=f'Unhandled webhook received: {event["type"]}',
            status=200)

    def handle_payment_intent_succeeded(self, event):
        """
        Handle the payment_intent.succeeded webhook from Stripe
        """
        intent = event.data.object
        pid = intent.id
        bag = intent.metadata.bag
        save_info = intent.metadata.save_info
        slot = find_slot(intent.metadata.get('slot'))

        # Get the customer's details from the payment method
        payment_method = stripe.PaymentMethod.retrieve(intent.payment_method)
        billing_details = payment_method.billing_details

        # Update the profile if the customer ticked "save my details"
        profile = None
        username = intent.metadata.username
        if username != 'AnonymousUser':
            profile = UserProfile.objects.filter(
                user__username=username).first()
            if profile and save_info == 'true':
                profile.default_full_name = billing_details.name
                profile.default_phone_number = billing_details.phone
                profile.save()

        # The customer's welcome code, if they used one
        discount_code = None
        if profile:
            discount_code = DiscountCode.objects.filter(
                user_profile=profile,
                code=intent.metadata.get('discount_code', ''),
                used=False,
            ).first()

        # The checkout view normally creates the order first,
        # so wait up to 5 seconds for it before creating it here
        order = None
        attempt = 1
        while attempt <= 5:
            order = Order.objects.filter(stripe_pid=pid).first()
            if order:
                break
            attempt += 1
            time.sleep(1)

        if order:
            self._send_confirmation_email(order)
            return HttpResponse(
                content=(f'Webhook received: {event["type"]} | SUCCESS: '
                         'Verified order already in database'),
                status=200)

        try:
            order = Order.objects.create(
                user_profile=profile,
                full_name=billing_details.name,
                email=billing_details.email,
                phone_number=billing_details.phone,
                collection_slot=slot,
                original_bag=bag,
                stripe_pid=pid,
            )
            create_line_items(order, json.loads(bag))
            if discount_code:
                apply_code_to_order(order, discount_code)
        except Exception as e:
            if order:
                order.delete()
            return HttpResponse(
                content=f'Webhook received: {event["type"]} | ERROR: {e}',
                status=500)

        self._send_confirmation_email(order)
        return HttpResponse(
            content=(f'Webhook received: {event["type"]} | SUCCESS: '
                     'Created order in webhook'),
            status=200)

    def handle_payment_intent_payment_failed(self, event):
        """
        Handle the payment_intent.payment_failed webhook from Stripe
        """
        return HttpResponse(
            content=f'Webhook received: {event["type"]}',
            status=200)
