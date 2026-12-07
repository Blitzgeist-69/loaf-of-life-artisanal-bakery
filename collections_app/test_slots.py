from datetime import date, time

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import CollectionSlot
from .slots import create_missing_slots

# The tests use a fixed week so the results never change:
# Monday 7 December 2026 is "today". Sundays are 13 and 20 December.
TODAY = date(2026, 12, 7)


class CollectionSlotModelTests(TestCase):

    def make_slot(self, **changes):
        fields = {
            'date': date(2026, 12, 8),
            'start_time': time(8, 0),
            'end_time': time(10, 0),
        }
        fields.update(changes)
        return CollectionSlot(**fields)

    def test_str_shows_date_and_times(self):
        self.assertEqual(
            str(self.make_slot()), 'Tue 08 Dec 2026, 08:00 to 10:00')

    def test_capacity_defaults_to_4(self):
        self.assertEqual(self.make_slot().capacity, 4)

    def test_capacity_must_be_at_least_1(self):
        with self.assertRaises(ValidationError):
            self.make_slot(capacity=0).full_clean()

    def test_end_time_must_be_after_start_time(self):
        with self.assertRaises(ValidationError):
            self.make_slot(end_time=time(8, 0)).full_clean()

    def test_sunday_slots_are_refused(self):
        with self.assertRaises(ValidationError):
            self.make_slot(date=date(2026, 12, 13)).full_clean()

    def test_two_slots_cannot_start_at_the_same_time(self):
        self.make_slot().save()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.make_slot(end_time=time(9, 0)).save()


class SlotGeneratorTests(TestCase):

    def test_creates_5_slots_a_day_for_the_next_14_days(self):
        created = create_missing_slots(today=TODAY)
        self.assertEqual(created, 60)  # 12 open days x 5 slots
        first = CollectionSlot.objects.first()
        last = CollectionSlot.objects.last()
        self.assertEqual(first.date, date(2026, 12, 8))
        self.assertEqual(first.start_time, time(8, 0))
        self.assertEqual(last.date, date(2026, 12, 21))
        self.assertEqual(last.end_time, time(17, 0))

    def test_no_slots_on_sundays(self):
        create_missing_slots(today=TODAY)
        sundays = [s for s in CollectionSlot.objects.all()
                   if s.date.weekday() == 6]
        self.assertEqual(sundays, [])

    def test_new_slots_have_capacity_4_and_are_active(self):
        create_missing_slots(today=TODAY)
        self.assertFalse(
            CollectionSlot.objects.exclude(capacity=4).exists())
        self.assertFalse(
            CollectionSlot.objects.filter(is_active=False).exists())

    def test_running_twice_creates_no_duplicates(self):
        create_missing_slots(today=TODAY)
        created_again = create_missing_slots(today=TODAY)
        self.assertEqual(created_again, 0)
        self.assertEqual(CollectionSlot.objects.count(), 60)

    def test_staff_changes_are_left_alone(self):
        CollectionSlot.objects.create(
            date=date(2026, 12, 8), start_time=time(8, 0),
            end_time=time(10, 0), capacity=2, is_active=False)
        create_missing_slots(today=TODAY)
        slot = CollectionSlot.objects.get(
            date=date(2026, 12, 8), start_time=time(8, 0))
        self.assertEqual(slot.capacity, 2)
        self.assertFalse(slot.is_active)
        self.assertEqual(CollectionSlot.objects.count(), 60)
