from django.contrib.auth.models import User
from django.db import models

from products.models import Product


class Review(models.Model):
    RATING_CHOICES = [(number, str(number)) for number in range(1, 6)]

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'user'],
                name='one_review_per_product_per_user',
            ),
        ]

    def __str__(self):
        return f'{self.rating}/5 for {self.product} by {self.user}'
