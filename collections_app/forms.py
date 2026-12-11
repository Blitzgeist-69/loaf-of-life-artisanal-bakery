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
        Checks that need more than one field: no two slots starting
        at the same time, and capacity never below current bookings.
        """
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        start = cleaned_data.get('start_time')
        capacity = cleaned_data.get('capacity')

        if date and start:
            clash = CollectionSlot.objects.filter(
                date=date, start_time=start).exclude(pk=self.instance.pk)
            if clash.exists():
                raise forms.ValidationError(
                    'There is already a slot starting at that time '
                    'on that date.')

        if self.instance.pk and capacity is not None:
            booked = self.instance.orders.exclude(
                status='cancelled').count()
            if capacity < booked:
                raise forms.ValidationError(
                    f'This slot already has {booked} orders, so its '
                    f'capacity cannot be lower than {booked}.')

        return cleaned_data
