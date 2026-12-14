# Adapted from Code Institute's Boutique Ado walkthrough

from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):

    class Meta:
        verbose_name_plural = 'Categories'

    name = models.CharField(max_length=254)
    friendly_name = models.CharField(max_length=254, null=True, blank=True)

    def __str__(self):
        return self.name

    def get_friendly_name(self):
        return self.friendly_name


class Product(models.Model):
    category = models.ForeignKey(
        'Category', null=True, blank=True, on_delete=models.SET_NULL)
    sku = models.CharField(max_length=254, null=True, blank=True)
    name = models.CharField(max_length=254)
    description = models.TextField()
    allergens = models.CharField(max_length=254)
    image = models.ImageField(null=True, blank=True)

    def __str__(self):
        return self.name


class ProductVariant(models.Model):
    SIZE_CHOICES = [
        ('Half loaf', 'Half loaf'),
        ('Full loaf', 'Full loaf'),
        ('6 inch', '6 inch'),
        ('8 inch', '8 inch'),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='variants',
    )
    size_label = models.CharField(max_length=20, choices=SIZE_CHOICES)
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    sku = models.CharField(max_length=254, unique=True)

    class Meta:
        ordering = ['product', 'price']
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'size_label'],
                name='unique_size_per_product',
            ),
        ]

    def __str__(self):
        return f'{self.product.name} ({self.size_label})'
