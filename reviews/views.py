from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.views.decorators.http import require_POST

from products.models import Product
from .forms import ReviewForm
from .models import Review
from .utils import has_bought


def reviews_url(product):
    """The product page, scrolled to its reviews."""
    return reverse('product_detail', args=[product.id]) + '#reviews'


def get_own_review(request, review_id):
    """The review, or a 403 if it belongs to someone else."""
    review = get_object_or_404(Review, pk=review_id)
    if review.user != request.user:
        raise PermissionDenied
    return review


@login_required
@require_POST
def add_review(request, product_id):
    """ Post a review of a product the customer has bought """
    product = get_object_or_404(Product, pk=product_id)
    if not has_bought(request.user, product):
        raise PermissionDenied

    if Review.objects.filter(product=product, user=request.user).exists():
        messages.error(request, (
            'You have already reviewed this product. '
            'You can edit your review instead.'))
        return redirect(reviews_url(product))

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.user = request.user
        review.save()
        messages.success(request, 'Thank you, your review has been posted.')
    else:
        messages.error(
            request, 'Please choose a rating and write a comment.')
    return redirect(reviews_url(product))


@login_required
def edit_review(request, review_id):
    """ Edit the customer's own review """
    review = get_own_review(request, review_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your review has been updated.')
            return redirect(reviews_url(review.product))
        messages.error(
            request, 'Please choose a rating and write a comment.')
    else:
        form = ReviewForm(instance=review)

    template = 'reviews/edit_review.html'
    context = {
        'form': form,
        'review': review,
    }
    return render(request, template, context)


@login_required
def delete_review(request, review_id):
    """ Ask to confirm, then delete the customer's own review """
    review = get_own_review(request, review_id)

    if request.method == 'POST':
        product = review.product
        review.delete()
        messages.success(request, 'Your review has been deleted.')
        return redirect(reviews_url(product))

    template = 'reviews/delete_review.html'
    context = {
        'review': review,
    }
    return render(request, template, context)
