# Adapted from Code Institute's Boutique Ado walkthrough
from django.shortcuts import render

from products.models import Product


def index(request):
    """ The home page, with three featured breads and three cakes """
    context = {
        'breads': Product.objects.filter(
            category__name='bread').order_by('pk')[:3],
        'cakes': Product.objects.filter(
            category__name='cakes').order_by('pk')[:3],
    }
    return render(request, 'home/index.html', context)
