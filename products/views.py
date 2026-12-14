# Adapted from Code Institute's Boutique Ado walkthrough

from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Min, Avg, ProtectedError
from django.db.models.functions import Lower
from django.db import transaction
from loaf_of_life.decorators import staff_required

from .models import Product, Category
from .forms import ProductForm, variant_formset
from reviews.forms import ReviewForm
from reviews.utils import has_bought


# Create your views here.

# Words customers might search for, and the word the products use
SEARCH_ALIASES = {
    'loaf': 'bread',
    'loaves': 'bread',
    'breads': 'bread',
    'cakes': 'cake',
    'gateau': 'gâteau',
    'gateaux': 'gâteau',
}


def all_products(request):
    """ A view to show all products, including sorting and search queries """

    products = Product.objects.all()
    query = None
    categories = None
    sort = None
    direction = None

    if request.GET:
        if 'sort' in request.GET:
            sortkey = request.GET['sort']
            sort = sortkey
            if sortkey == 'name':
                sortkey = 'lower_name'
                products = products.annotate(lower_name=Lower('name'))
            elif sortkey == 'price':
                sortkey = 'min_price'
                products = products.annotate(
                    min_price=Min('variants__price'))
            elif sortkey == 'category':
                sortkey = 'category__name'
            else:
                sortkey = None
            if 'direction' in request.GET:
                direction = request.GET['direction']
                if direction == 'desc' and sortkey:
                    sortkey = f'-{sortkey}'
            if sortkey:
                products = products.order_by(sortkey)

        if 'category' in request.GET:
            categories = request.GET['category'].split(',')
            products = products.filter(category__name__in=categories)
            categories = Category.objects.filter(name__in=categories)

        if 'q' in request.GET:
            query = request.GET['q']
            if not query:
                messages.error(
                    request, "You didn't enter any search criteria!")
                return redirect(reverse('products'))

            search = query.strip().lower()
            search = SEARCH_ALIASES.get(search, search)
            queries = (
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(category__friendly_name__icontains=search)
            )
            products = products.filter(queries)

    current_sorting = f'{sort}_{direction}'

    context = {
        'products': products,
        'search_term': query,
        'current_categories': categories,
        'current_sorting': current_sorting,
    }

    return render(request, 'products/products.html', context)


def product_detail(request, product_id):
    """ A view to show individual product details and reviews """

    product = get_object_or_404(Product, pk=product_id)
    reviews = product.reviews.select_related('user')

    user_review = None
    can_review = False
    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()
        can_review = (user_review is None
                      and has_bought(request.user, product))

    context = {
        'product': product,
        'reviews': reviews,
        'review_count': reviews.count(),
        'average_rating': reviews.aggregate(Avg('rating'))['rating__avg'],
        'user_review': user_review,
        'can_review': can_review,
        'review_form': ReviewForm(),
    }

    return render(request, 'products/product_detail.html', context)


@staff_required
def add_product(request):
    """ Add a product and its sizes """
    VariantFormSet = variant_formset(extra=2)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        formset = VariantFormSet(request.POST, prefix='sizes')
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                product = form.save()
                formset.instance = product
                formset.save()
            messages.success(request, f'Added {product.name}.')
            return redirect(reverse('product_detail', args=[product.id]))
        messages.error(request, (
            'Failed to add product. Please check the form, including '
            'at least one size.'))
    else:
        form = ProductForm()
        formset = VariantFormSet(prefix='sizes')

    template = 'products/add_product.html'
    context = {
        'form': form,
        'formset': formset,
    }

    return render(request, template, context)


@staff_required
def edit_product(request, product_id):
    """ Edit a product and its sizes """
    product = get_object_or_404(Product, pk=product_id)
    VariantFormSet = variant_formset(extra=1)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        formset = VariantFormSet(
            request.POST, instance=product, prefix='sizes')
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                    formset.save()
            except ProtectedError:
                messages.error(request, (
                    'A size that customers have ordered cannot be removed, '
                    'so nothing was changed. You can change its price '
                    'instead.'))
                return redirect(reverse('edit_product', args=[product.id]))
            messages.success(request, f'Updated {product.name}.')
            return redirect(reverse('product_detail', args=[product.id]))
        messages.error(request, (
            'Failed to update product. Please check the form, including '
            'at least one size.'))
    else:
        form = ProductForm(instance=product)
        formset = VariantFormSet(instance=product, prefix='sizes')

    template = 'products/edit_product.html'
    context = {
        'form': form,
        'formset': formset,
        'product': product,
    }

    return render(request, template, context)


@staff_required
def delete_product(request, product_id):
    """ Ask to confirm, then delete a product that has never been ordered """
    product = get_object_or_404(Product, pk=product_id)

    if request.method == 'POST':
        try:
            product.delete()
        except ProtectedError:
            messages.error(request, (
                f'{product.name} has been ordered, so it cannot be '
                'deleted. Order history must stay complete.'))
            return redirect(reverse('product_detail', args=[product.id]))
        messages.success(request, f'Deleted {product.name}.')
        return redirect(reverse('products'))

    template = 'products/delete_product.html'
    context = {
        'product': product,
    }

    return render(request, template, context)
