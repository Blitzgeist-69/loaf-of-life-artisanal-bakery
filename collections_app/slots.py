# Collection slot rules for Loaf of Life
from datetime import time, timedelta

from django.utils import timezone

from .models import CollectionSlot

SLOT_TIMES = [
    (time(8, 0), time(10, 0)),
    (time(10, 0), time(12, 0)),
    (time(12, 0), time(14, 0)),
    (time(14, 0), time(16, 0)),
    (time(16, 0), time(17, 0)),
]
BOOKING_WINDOW_DAYS = 14
SUNDAY = 6  # Python's weekday(): Monday is 0, Sunday is 6


def create_missing_slots(today=None):
    """
    Create any missing slots from tomorrow to 14 days ahead,
    skipping Sundays. Existing slots are never changed, so
    staff edits and deactivated slots are kept.
    Returns the number of slots created.
    """
    if today is None:
        today = timezone.localdate()
    created = 0
    for days_ahead in range(1, BOOKING_WINDOW_DAYS + 1):
        day = today + timedelta(days=days_ahead)
        if day.weekday() == SUNDAY:
            continue
        for start, end in SLOT_TIMES:
            slot, was_created = CollectionSlot.objects.get_or_create(
                date=day, start_time=start, defaults={'end_time': end})
            if was_created:
                created += 1
    return created
