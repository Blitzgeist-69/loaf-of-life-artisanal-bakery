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

    def clean(self):
        """
        Capacity can never go below the slot's current bookings.
        """
        cleaned_data = super().clean()
        capacity = cleaned_data.get('capacity')

        if self.instance.pk and capacity is not None:
            booked = self.instance.orders.exclude(
                status='cancelled').count()
            if capacity < booked:
                raise forms.ValidationError(
                    f'This slot already has {booked} orders, so its '
                    f'capacity cannot be lower than {booked}.')

        return cleaned_data

