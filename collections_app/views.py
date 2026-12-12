from django.db.models import Count, Q, ProtectedError
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib import messages

from loaf_of_life.decorators import staff_required
from .forms import CollectionSlotForm
from .models import CollectionSlot
from .slots import create_missing_slots, SLOT_TIMES


def render_slot_page(request, form, editing=None):
    """ Slot list with the add or edit form beside it. """
    create_missing_slots()
    slots = list(CollectionSlot.objects.filter(
        date__gte=timezone.localdate()
    ).annotate(
        booked=Count('orders', filter=~Q(orders__status='cancelled'))
    ).order_by('date', 'start_time'))

    # Standard slots are recreated by the generator if deleted,
    # so the page offers Deactivate for them instead of Delete
    for slot in slots:
        slot.is_standard = (slot.start_time, slot.end_time) in SLOT_TIMES

    template = 'collections_app/slots.html'
    context = {
        'slots': slots,
        'form': form,
        'editing': editing,
    }
    return render(request, template, context)


@staff_required
def slot_list(request):
    """ Show upcoming slots and add a new one """
    if request.method == 'POST':
        form = CollectionSlotForm(request.POST)
        if form.is_valid():
            slot = form.save()
            messages.success(request, f'Added {slot}.')
            return redirect('slot_list')
        messages.error(request, 'Slot not saved. Please check the form.')
    else:
        form = CollectionSlotForm()
    return render_slot_page(request, form)


@staff_required
def edit_slot(request, slot_id):
    """ Change a slot's times, capacity or whether it can be booked """
    slot = get_object_or_404(CollectionSlot, pk=slot_id)
    if request.method == 'POST':
        form = CollectionSlotForm(request.POST, instance=slot)
        if form.is_valid():
            slot = form.save()
            messages.success(request, f'Updated {slot}.')
            return redirect('slot_list')
        messages.error(request, 'Slot not saved. Please check the form.')
    else:
        form = CollectionSlotForm(instance=slot)
    return render_slot_page(request, form, editing=slot)


@staff_required
def delete_slot(request, slot_id):
    """ Ask to confirm, then delete a slot that has no orders """
    slot = get_object_or_404(CollectionSlot, pk=slot_id)

    if request.method == 'POST':
        try:
            slot.delete()
        except ProtectedError:
            messages.error(request, (
                f'{slot} has orders, so it cannot be deleted. Untick '
                'Active instead to stop new bookings.'))
            return redirect('slot_list')
        messages.success(request, f'Deleted {slot}.')
        return redirect('slot_list')

    template = 'collections_app/delete_slot.html'
    context = {
        'slot': slot,
    }
    return render(request, template, context)
