# Adapted from Code Institute's Boutique Ado walkthrough

from django import forms
from .models import UserProfile


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('default_full_name', 'default_phone_number',)
        labels = {
            'default_full_name': 'Full name',
            'default_phone_number': 'Phone number',
        }

    def __init__(self, *args, **kwargs):
        """
        Add classes to the inputs
        """
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = (
                'border-black rounded-0 profile-form-input')
