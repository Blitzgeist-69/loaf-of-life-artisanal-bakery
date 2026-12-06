# Adapted from Code Institute's Boutique Ado walkthrough

from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ('full_name', 'email', 'phone_number',)
        labels = {
            'full_name': 'Full name',
            'email': 'Email address',
            'phone_number': 'Phone number',
        }

    def __init__(self, *args, **kwargs):
        """
        Add classes and set autofocus on the first field
        """
        super().__init__(*args, **kwargs)
        self.fields['full_name'].widget.attrs['autofocus'] = True
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'stripe-style-input'
