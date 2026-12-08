# Adapted from Code Institute's Boutique Ado walkthrough

import uuid
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Sum
from django.utils import timezone

from products.models import ProductVariant
from profiles.models import UserProfile

CHANGE_CUTOFF_TIME = time(18, 0)


class Order(models.Model):
    STATUS_CHOICES = [
        ('paid', 'Paid'),
        ('ready', 'Ready'),
        ('collected', 'Collected'),
        ('cancelled', 'Cancelled'),
    ]

    order_number = models.CharField(max_length=32, editable=False)
    user_profile = models.ForeignKey(
        UserProfile, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='orders')
    full_name = models.CharField(max_length=50)
    email = models.EmailField(max_length=254)
    phone_number = models.CharField(max_length=20)
    collection_slot = models.ForeignKey(
        'collections_app.CollectionSlot', on_delete=models.PROTECT,
        null=True, blank=True, related_name='orders')
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='paid')
    order_total = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)
    grand_total = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)
    original_bag = models.TextField(default='')
    stripe_pid = models.CharField(max_length=254, default='')

    def _generate_order_number(self):
        """
        Generate a random, unique order number using UUID
        """
        return uuid.uuid4().hex.upper()

    def update_total(self):
        """
        Update the totals each time a line item is added or removed.
        Orders are collected, so there is no delivery charge.
        """
        self.order_total = self.lineitems.aggregate(
            Sum('lineitem_total'))['lineitem_total__sum'] or 0
        self.grand_total = self.order_total - self.discount_amount
        self.save()

    def has_cake(self):
        """True if any line on this order is a cake."""
        return self.lineitems.filter(
            variant__product__category__name='cakes').exists()

    def change_cutoff(self):
        """
        The last moment the customer can change or cancel:
        6pm the day before collection, or 6pm two days before
        if the order contains a cake. None if there's no slot.
        """
        if self.collection_slot is None:
            return None
        days_before = 2 if self.has_cake() else 1
        cutoff_date = self.collection_slot.date - timedelta(days=days_before)
        return timezone.make_aware(
            datetime.combine(cutoff_date, CHANGE_CUTOFF_TIME))

    def can_be_changed(self, now=None):
        """True if the order is paid and the cutoff hasn't passed."""
        if now is None:
            now = timezone.now()
        cutoff = self.change_cutoff()
        return self.status == 'paid' and cutoff is not None and now < cutoff

    def save(self, *args, **kwargs):
        """
        Override the original save method to set the order number
        if it hasn't been set already.
        """
        if not self.order_number:
            self.order_number = self._generate_order_number()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number


class OrderLineItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name='lineitems')
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT)
    sliced = models.BooleanField(default=False)
    iced_message = models.CharField(max_length=30, blank=True, default='')
    message_charge = models.DecimalField(
        max_digits=6, decimal_places=2, default=0, editable=False)
    quantity = models.IntegerField(default=0)
    lineitem_total = models.DecimalField(
        max_digits=6, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        """
        Work out the message charge and line total from the
        variant's price in the database, then save.
        """
        if self.iced_message:
            self.message_charge = settings.MESSAGE_CHARGE
        else:
            self.message_charge = Decimal('0.00')
        self.lineitem_total = (
            self.variant.price + self.message_charge) * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f'SKU {self.variant.sku} on order {self.order.order_number}'
