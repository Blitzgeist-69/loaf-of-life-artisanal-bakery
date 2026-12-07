from datetime import datetime
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class CollectionSlot(models.Model):
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    capacity = models.PositiveIntegerField(
        default=4, validators=[MinValueValidator(1)])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['date', 'start_time']
        constraints = [
            models.UniqueConstraint(
                fields=['date', 'start_time'],
                name='unique_slot_start',
            ),
        ]

    def clean(self):
        """Checks used by the admin and any form for slots."""
        if (self.start_time and self.end_time
                and self.end_time <= self.start_time):
            raise ValidationError(
                {'end_time': 'The end time must be after the start time.'})
        if self.date and self.date.weekday() == 6:
            raise ValidationError(
                {'date': 'The bakery is closed on Sundays.'})

    def start_datetime(self):
        """The slots start as a UK date and time."""
        return timezone.make_aware(
            datetime.combine(self.date, self.start_time))

    def is_full(self):
        """True when orders that aren't cancelled fill every place."""
        booked = self.orders.exclude(status='cancelled').count()
        return booked >= self.capacity

    def __str__(self):
        return (f'{self.date:%a %d %b %Y}, '
                f'{self.start_time:%H:%M} to {self.end_time:%H:%M}')
