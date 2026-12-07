# Collection slot rules for Loaf of Life
from datetime import time, timedelta, datetime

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
BREAD_CUTOFF = time(18, 0)
CAKE_NOTICE = timedelta(hours=48)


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


def earliest_collection(has_cake, now=None):
    """
    The earliest date and time an order can be collected.
    Bread: tomorrow if ordered before 6pm, otherwise the day after.
    Cakes: at least 48 hours from now.
    """
    if now is None:
        now = timezone.localtime()
    days = 1 if now.time() < BREAD_CUTOFF else 2
    earliest = timezone.make_aware(
        datetime.combine(now.date() + timedelta(days=days), time(0, 0)))
    if has_cake:
        earliest = max(earliest, now + CAKE_NOTICE)
    return earliest


def bookable_slots(has_cake, now=None):
    """
    The slots to show at checkout: active, not Sunday, within the
    booking window and after the lead time. Full slots are included
    so the page can show them as Full.
    """
    if now is None:
        now = timezone.localtime()
    earliest = earliest_collection(has_cake, now)
    last_day = now.date() + timedelta(days=BOOKING_WINDOW_DAYS)
    slots = CollectionSlot.objects.filter(
        is_active=True,
        date__gte=earliest.date(),
        date__lte=last_day,
    )
    return [
        slot for slot in slots
        if slot.date.weekday() != SUNDAY
        and slot.start_datetime() >= earliest
    ]


def slot_is_bookable(slot, has_cake, now=None):
    """True if this slot can be booked for this bag right now."""
    return slot in bookable_slots(has_cake, now) and not slot.is_full()


def find_slot(slot_id):
    """Return the slot with this id, or None if the id isn't valid."""
    if not str(slot_id).isdigit():
        return None
    return CollectionSlot.objects.filter(pk=slot_id).first()
