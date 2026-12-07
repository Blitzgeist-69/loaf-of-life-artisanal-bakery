from django.contrib import admin

from .models import CollectionSlot


class CollectionSlotAdmin(admin.ModelAdmin):
    list_display = ('date', 'start_time', 'end_time', 'capacity',
                    'is_active',)
    list_editable = ('capacity', 'is_active',)
    list_filter = ('is_active', 'date',)
    ordering = ('date', 'start_time',)


admin.site.register(CollectionSlot, CollectionSlotAdmin)
