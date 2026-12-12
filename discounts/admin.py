from django.contrib import admin

from .models import DiscountCode


class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'user_profile', 'percent', 'used', 'used_at',
                    'order',)
    list_filter = ('used',)
    readonly_fields = ('used_at', 'order',)


admin.site.register(DiscountCode, DiscountCodeAdmin)
