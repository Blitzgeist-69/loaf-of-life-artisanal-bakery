# Adapted from Code Institute's Boutique Ado walkthrough

from django.contrib import admin
from .models import Product, Category, ProductVariant

# Register your models here.

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 0

class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'sku',
        'name',
        'category',
        'image',
    )

    ordering = ('sku',)
    inlines = [ProductVariantInline]

class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'friendly_name',
    )

admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)