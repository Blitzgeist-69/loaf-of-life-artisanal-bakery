from datetime import date, time, datetime

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from checkout.models import Order
from .models import CollectionSlot
from .slots import create_missing_slots, bookable_slots, slot_is_bookable

# The tests use a fixed week so the results never change:
# Monday 7 December 2026 is "today". Sundays are 13 and 20 December.
TODAY = date(2026, 12, 7)


def uk_time(day, hour, minute=0):
    """A UK date and time in December 2026."""
    return timezone.make_aware(datetime(2026, 12, day, hour, minute))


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


class LeadTimeTests(TestCase):

    def setUp(self):
        create_missing_slots(today=TODAY)

    def first_slot(self, has_cake, now):
        return bookable_slots(has_cake, now=now)[0]

    def test_bread_ordered_before_6pm_can_be_collected_tomorrow(self):
        slot = self.first_slot(False, uk_time(7, 17, 59))
        self.assertEqual(slot.date, date(2026, 12, 8))
        self.assertEqual(slot.start_time, time(8, 0))

    def test_bread_ordered_at_6pm_waits_until_the_day_after(self):
        slot = self.first_slot(False, uk_time(7, 18, 0))
        self.assertEqual(slot.date, date(2026, 12, 9))
        self.assertEqual(slot.start_time, time(8, 0))

    def test_cakes_need_48_hours_notice(self):
        slot = self.first_slot(True, uk_time(7, 10, 0))
        self.assertEqual(slot.date, date(2026, 12, 9))
        self.assertEqual(slot.start_time, time(10, 0))

    def test_cake_notice_ending_on_sunday_moves_to_monday(self):
        slot = self.first_slot(True, uk_time(11, 15, 0))
        self.assertEqual(slot.date, date(2026, 12, 14))
        self.assertEqual(slot.start_time, time(8, 0))

    def test_sunday_slots_are_never_offered(self):
        CollectionSlot.objects.create(
            date=date(2026, 12, 13), start_time=time(8, 0),
            end_time=time(10, 0))
        slots = bookable_slots(False, now=uk_time(7, 10, 0))
        self.assertFalse(any(s.date.weekday() == 6 for s in slots))

    def test_nothing_is_offered_more_than_14_days_ahead(self):
        CollectionSlot.objects.create(
            date=date(2026, 12, 22), start_time=time(8, 0),
            end_time=time(10, 0))
        slots = bookable_slots(False, now=uk_time(7, 10, 0))
        self.assertEqual(slots[-1].date, date(2026, 12, 21))

    def test_deactivated_slots_are_not_offered(self):
        CollectionSlot.objects.filter(
            date=date(2026, 12, 8)).update(is_active=False)
        slot = self.first_slot(False, uk_time(7, 10, 0))
        self.assertEqual(slot.date, date(2026, 12, 9))


class FullSlotTests(TestCase):

    def setUp(self):
        create_missing_slots(today=TODAY)
        self.slot = CollectionSlot.objects.get(
            date=date(2026, 12, 9), start_time=time(12, 0))
        self.slot.capacity = 2
        self.slot.save()
        self.now = uk_time(7, 10, 0)

    def book(self, status='paid'):
        Order.objects.create(
            full_name='Test Customer',
            email='test@example.com',
            phone_number='07700900000',
            collection_slot=self.slot,
            status=status,
        )

    def test_slot_with_room_can_be_booked(self):
        self.book()
        self.assertFalse(self.slot.is_full())
        self.assertTrue(slot_is_bookable(self.slot, False, now=self.now))

    def test_slot_at_capacity_is_full_and_cannot_be_booked(self):
        self.book()
        self.book()
        self.assertTrue(self.slot.is_full())
        self.assertFalse(slot_is_bookable(self.slot, False, now=self.now))

    def test_cancelled_orders_free_their_place(self):
        self.book()
        self.book(status='cancelled')
        self.assertFalse(self.slot.is_full())

    def test_full_slot_is_still_listed_so_it_can_show_as_full(self):
        self.book()
        self.book()
        self.assertIn(self.slot, bookable_slots(False, now=self.now))

    def test_slot_too_soon_for_a_cake_cannot_be_booked(self):
        tomorrow = CollectionSlot.objects.get(
            date=date(2026, 12, 8), start_time=time(8, 0))
        self.assertFalse(slot_is_bookable(tomorrow, True, now=self.now))
