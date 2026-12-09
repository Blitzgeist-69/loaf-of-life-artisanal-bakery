from django.test import TestCase
from django.urls import reverse


class ProductSearchTests(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def search(self, term):
        response = self.client.get(reverse('products'), {'q': term})
        return [product.name for product in response.context['products']]

    def test_search_for_cake_finds_victoria_sponge(self):
        self.assertIn('Victoria Sponge', self.search('cake'))

    def test_search_for_cake_finds_all_four_cakes(self):
        self.assertEqual(len(self.search('cake')), 4)

    def test_search_for_bread_finds_all_six_loaves(self):
        self.assertEqual(len(self.search('bread')), 6)

    def test_search_still_finds_products_by_name(self):
        self.assertIn('Rye & Caraway Loaf', self.search('rye'))

    def test_search_for_loaves_finds_all_six_loaves(self):
        self.assertEqual(len(self.search('loaves')), 6)

    def test_search_for_gateau_without_accent_finds_black_forest(self):
        self.assertIn('Black Forest Gâteau', self.search('gateau'))

    def test_search_for_loaf_finds_all_six_loaves(self):
        self.assertEqual(len(self.search('loaf')), 6)
