# Adapted from Code Institute's Boutique Ado walkthrough

from django.contrib import admin
from .models import Order, OrderLineItem


class OrderLineItemAdminInline(admin.TabularInline):
    model = OrderLineItem
    readonly_fields = ('message_charge', 'lineitem_total',)
    extra = 0


class OrderAdmin(admin.ModelAdmin):
    inlines = (OrderLineItemAdminInline,)

    readonly_fields = ('order_number', 'date', 'order_total',
                       'discount_amount', 'grand_total',
                       'original_bag', 'stripe_pid',)

    fields = ('order_number', 'user_profile', 'date', 'status', 'collection_slot',
              'full_name', 'email', 'phone_number', 'order_total',
              'discount_amount', 'grand_total', 'original_bag',
              'stripe_pid',)

    list_display = ('order_number', 'date', 'collection_slot', 'full_name',
                    'status', 'grand_total',)

    list_filter = ('status', 'collection_slot__date',)

    ordering = ('-date',)


admin.site.register(Order, OrderAdmin)
