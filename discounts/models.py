from django.db import models

from checkout.models import Order
from profiles.models import UserProfile


class DiscountCode(models.Model):
    user_profile = models.OneToOneField(
        UserProfile, on_delete=models.CASCADE, related_name='discount_code')
    code = models.CharField(max_length=20, unique=True)
    percent = models.PositiveIntegerField(default=10)
    used = models.BooleanField(default=False)
    used_at = models.DateTimeField(null=True, blank=True)
    order = models.ForeignKey(
        Order, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='discount_codes')

    def __str__(self):
        return f'{self.code} ({self.percent}% for {self.user_profile})'
