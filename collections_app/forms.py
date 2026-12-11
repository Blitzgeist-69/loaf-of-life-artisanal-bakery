from django import forms

from .models import CollectionSlot


class CollectionSlotForm(forms.ModelForm):

    class Meta:
        model = CollectionSlot
        fields = ('date', 'start_time', 'end_time', 'capacity', 'is_active')
        widgets = {
            'date': forms.DateInput(
                format='%Y-%m-%d', attrs={'type': 'date'}),
            'start_time': forms.TimeInput(
                format='%H:%M', attrs={'type': 'time'}),
            'end_time': forms.TimeInput(
                format='%H:%M', attrs={'type': 'time'}),
        }
        labels = {
            'start_time': 'Start',
            'end_time': 'End',
            'capacity': 'Capacity (orders)',
            'is_active': 'Active (customers can book it)',
        }
