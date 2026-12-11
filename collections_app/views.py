from django.db.models import Count, Q
from django.shortcuts import render, get_object_or_404
from django.utils import timezone

from loaf_of_life.decorators import staff_required
from .forms import CollectionSlotForm
from .models import CollectionSlot
from .slots import create_missing_slots


def render_slot_page(request, form, editing=None):
    """ Slot list with the add or edit form beside it. """
    create_missing_slots()
    slots = CollectionSlot.objects.filter(
        date__gte=timezone.localdate()
    ).annotate(
        booked=Count('orders', filter=~Q(orders__status='cancelled'))
    )

    template = 'collections_app/slots.html'
    context = {
        'slots': slots,
        'form': form,
        'editing': editing,
    }
    return render(request, template, context)


@staff_required
def slot_list(request):
    """ Show upcoming slots and the form to add one """
    form = CollectionSlotForm()
    return render_slot_page(request, form)


@staff_required
def edit_slot(request, slot_id):
    """ Show upcoming slots with one slot's details in the form """
    slot = get_object_or_404(CollectionSlot, pk=slot_id)
    form = CollectionSlotForm(instance=slot)
    return render_slot_page(request, form, editing=slot)
