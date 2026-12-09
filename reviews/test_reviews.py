from django.contrib.auth.models import User, AnonymousUser
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from checkout.models import Order, OrderLineItem
from products.models import Product, ProductVariant
from .models import Review
from .utils import has_bought

# Fixture ids used below:
# product 7 = Victoria Sponge (variant 13 = 6 inch, 14 = 8 inch)
# variant 4 = Traditional Sourdough Full loaf


class ReviewTestCase(TestCase):
    fixtures = ['categories_1', 'products_1', 'variants_1']

    def setUp(self):
        self.buyer = User.objects.create_user(
            'buyer', 'buyer@example.com', 'testpass123')
        self.other = User.objects.create_user(
            'other', 'other@example.com', 'testpass123')
        self.product = Product.objects.get(pk=7)
        self.buy(self.buyer, 13)

    def buy(self, user, variant_id, status='paid'):
        order = Order.objects.create(
            user_profile=user.userprofile,
            full_name='Test Customer',
            email=user.email,
            phone_number='07700900000',
            status=status,
        )
        OrderLineItem.objects.create(
            order=order,
            variant=ProductVariant.objects.get(pk=variant_id),
            quantity=1,
        )
        return order

    def login(self, user):
        self.client.login(username=user.username, password='testpass123')

    def make_review(self, user=None, rating=5, comment='Lovely and light.'):
        return Review.objects.create(
            product=self.product,
            user=user or self.buyer,
            rating=rating,
            comment=comment,
        )


class ReviewModelTests(ReviewTestCase):

    def test_str_shows_rating_product_and_customer(self):
        self.assertEqual(
            str(self.make_review()), '5/5 for Victoria Sponge by buyer')

    def test_rating_must_be_1_to_5(self):
        for rating in (0, 6):
            review = Review(product=self.product, user=self.buyer,
                            rating=rating, comment='Nice.')
            with self.assertRaises(ValidationError):
                review.full_clean()

    def test_comment_is_required(self):
        review = Review(product=self.product, user=self.buyer,
                        rating=4, comment='')
        with self.assertRaises(ValidationError):
            review.full_clean()

    def test_one_review_per_product_per_customer(self):
        self.make_review()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.make_review(rating=3)


class HasBoughtTests(ReviewTestCase):

    def test_customer_with_a_paid_order_has_bought_it(self):
        self.assertTrue(has_bought(self.buyer, self.product))

    def test_customer_without_an_order_has_not(self):
        self.assertFalse(has_bought(self.other, self.product))

    def test_cancelled_order_does_not_count(self):
        self.buy(self.other, 13, status='cancelled')
        self.assertFalse(has_bought(self.other, self.product))

    def test_buying_a_different_product_does_not_count(self):
        self.buy(self.other, 4)
        self.assertFalse(has_bought(self.other, self.product))

    def test_any_size_and_a_collected_order_count(self):
        self.buy(self.other, 14, status='collected')
        self.assertTrue(has_bought(self.other, self.product))

    def test_visitor_who_is_not_logged_in_has_not(self):
        self.assertFalse(has_bought(AnonymousUser(), self.product))


class AddReviewTests(ReviewTestCase):

    def post_review(self, rating='5', comment='Lovely and light.'):
        url = reverse('add_review', args=[self.product.id])
        return self.client.post(url, {'rating': rating, 'comment': comment})

    def test_buyer_can_post_a_review(self):
        self.login(self.buyer)
        self.post_review()
        review = Review.objects.get()
        self.assertEqual(review.user, self.buyer)
        self.assertEqual(review.rating, 5)

    def test_customer_who_has_not_bought_it_gets_403(self):
        self.login(self.other)
        response = self.post_review()
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Review.objects.exists())

    def test_visitor_is_sent_to_log_in(self):
        response = self.post_review()
        self.assertTrue(response.url.startswith(reverse('account_login')))
        self.assertFalse(Review.objects.exists())

    def test_second_review_of_the_same_product_is_refused(self):
        self.login(self.buyer)
        self.make_review()
        self.post_review(rating='2')
        self.assertEqual(Review.objects.count(), 1)

    def test_review_without_a_rating_is_refused(self):
        self.login(self.buyer)
        self.post_review(rating='')
        self.assertFalse(Review.objects.exists())


class EditAndDeleteReviewTests(ReviewTestCase):

    def setUp(self):
        super().setUp()
        self.review = self.make_review()

    def edit(self, rating='3', comment='Good, a little sweet.'):
        url = reverse('edit_review', args=[self.review.id])
        return self.client.post(url, {'rating': rating, 'comment': comment})

    def delete_url(self):
        return reverse('delete_review', args=[self.review.id])

    def test_author_can_edit_their_review(self):
        self.login(self.buyer)
        self.edit()
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 3)
        self.assertEqual(self.review.comment, 'Good, a little sweet.')

    def test_another_customer_cannot_edit_it(self):
        self.login(self.other)
        response = self.edit()
        self.assertEqual(response.status_code, 403)
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 5)

    def test_delete_asks_for_confirmation_first(self):
        self.login(self.buyer)
        response = self.client.get(self.delete_url())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Review.objects.filter(pk=self.review.id).exists())

    def test_author_can_delete_their_review(self):
        self.login(self.buyer)
        self.client.post(self.delete_url())
        self.assertFalse(Review.objects.filter(pk=self.review.id).exists())

    def test_another_customer_cannot_delete_it(self):
        self.login(self.other)
        response = self.client.post(self.delete_url())
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Review.objects.filter(pk=self.review.id).exists())


class ProductPageReviewTests(ReviewTestCase):

    def page(self):
        url = reverse('product_detail', args=[self.product.id])
        return self.client.get(url)

    def test_average_rating_and_count_are_shown(self):
        self.make_review(rating=5)
        self.buy(self.other, 13)
        self.make_review(user=self.other, rating=4)
        response = self.page()
        self.assertEqual(response.context['review_count'], 2)
        self.assertEqual(response.context['average_rating'], 4.5)
        self.assertContains(response, '4.5 out of 5')

    def test_buyer_who_has_not_reviewed_sees_the_form(self):
        self.login(self.buyer)
        self.assertTrue(self.page().context['can_review'])

    def test_customer_who_has_not_bought_it_cannot_review(self):
        self.login(self.other)
        response = self.page()
        self.assertFalse(response.context['can_review'])
        self.assertContains(response, 'Buy to leave a review')

    def test_reviewer_sees_their_review_not_the_form(self):
        self.login(self.buyer)
        review = self.make_review()
        response = self.page()
        self.assertFalse(response.context['can_review'])
        self.assertEqual(response.context['user_review'], review)
