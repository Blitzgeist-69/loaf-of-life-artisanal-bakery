from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Category, Product, ProductVariant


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


class ProductVariantModelTests(TestCase):

    def setUp(self):
        category = Category.objects.create(
            name='bread', friendly_name='Bread')
        self.product = Product.objects.create(
            category=category,
            name='Traditional Sourdough',
            description='A sourdough loaf.',
            allergens='Wheat (gluten)',
        )

    def make_variant(self, **changes):
        fields = {
            'product': self.product,
            'size_label': 'Full loaf',
            'price': Decimal('5.00'),
            'sku': 'BRD-SOUR-FULL',
        }
        fields.update(changes)
        return ProductVariant(**fields)

    def test_str_shows_product_and_size(self):
        variant = self.make_variant()
        variant.save()
        self.assertEqual(str(variant), 'Traditional Sourdough (Full loaf)')

    def test_size_must_be_one_of_the_four_choices(self):
        variant = self.make_variant(size_label='Giant loaf')
        with self.assertRaises(ValidationError):
            variant.full_clean()

    def test_price_must_be_at_least_one_penny(self):
        variant = self.make_variant(price=Decimal('0.00'))
        with self.assertRaises(ValidationError):
            variant.full_clean()

    def test_sku_must_be_unique(self):
        self.make_variant().save()
        same_sku = self.make_variant(size_label='Half loaf')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                same_sku.save()

    def test_product_cannot_have_the_same_size_twice(self):
        self.make_variant().save()
        same_size = self.make_variant(sku='BRD-SOUR-FULL-2')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                same_size.save()

    def test_variants_are_listed_cheapest_first(self):
        self.make_variant().save()
        self.make_variant(
            size_label='Half loaf',
            price=Decimal('3.10'),
            sku='BRD-SOUR-HALF',
        ).save()
        labels = [
            variant.size_label for variant in self.product.variants.all()
        ]
        self.assertEqual(labels, ['Half loaf', 'Full loaf'])

    def test_deleting_a_product_deletes_its_variants(self):
        self.make_variant().save()
        self.product.delete()
        self.assertEqual(ProductVariant.objects.count(), 0)


class ProductFixtureTests(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def test_fixtures_load_the_expected_counts(self):
        self.assertEqual(Category.objects.count(), 2)
        self.assertEqual(Product.objects.count(), 10)
        self.assertEqual(ProductVariant.objects.count(), 20)

    def test_breads_come_in_half_and_full_loaves(self):
        for product in Product.objects.filter(category__name='bread'):
            labels = list(
                product.variants.values_list('size_label', flat=True))
            self.assertEqual(labels, ['Half loaf', 'Full loaf'], product.name)

    def test_cakes_come_in_6_and_8_inch(self):
        for product in Product.objects.filter(category__name='cakes'):
            labels = list(
                product.variants.values_list('size_label', flat=True))
            self.assertEqual(labels, ['6 inch', '8 inch'], product.name)
