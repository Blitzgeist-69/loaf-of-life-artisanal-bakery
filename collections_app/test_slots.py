from datetime import date, time

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import CollectionSlot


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
