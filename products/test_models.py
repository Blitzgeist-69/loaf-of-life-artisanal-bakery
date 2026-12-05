from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Category, Product


class CategoryModelTests(TestCase):

    def test_str_returns_name(self):
        category = Category.objects.create(
            name='bread', friendly_name='Bread')
        self.assertEqual(str(category), 'bread')

    def test_get_friendly_name(self):
        category = Category.objects.create(
            name='cakes', friendly_name='Cakes')
        self.assertEqual(category.get_friendly_name(), 'Cakes')


class ProductModelTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name='bread', friendly_name='Bread')

    def test_str_returns_name(self):
        product = Product.objects.create(
            category=self.category,
            name='Traditional Sourdough',
            description='A sourdough loaf.',
            allergens='Wheat (gluten)',
        )
        self.assertEqual(str(product), 'Traditional Sourdough')

    def test_allergens_are_required(self):
        product = Product(
            category=self.category,
            name='Rye Loaf',
            description='A rye loaf.',
            allergens='',
        )
        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_sku_and_image_are_optional(self):
        product = Product(
            category=self.category,
            name='Rye Loaf',
            description='A rye loaf.',
            allergens='Rye (gluten)',
        )
        product.full_clean()

    def test_product_has_no_price_field(self):
        field_names = [field.name for field in Product._meta.get_fields()]
        self.assertNotIn('price', field_names)
