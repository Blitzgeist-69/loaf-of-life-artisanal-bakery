from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, reverse, get_object_or_404
from django.views.decorators.http import require_POST

from products.models import Product
from .forms import ReviewForm
from .models import Review
from .utils import has_bought


def reviews_url(product):
    """The product page, scrolled to its reviews."""
    return reverse('product_detail', args=[product.id]) + '#reviews'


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
