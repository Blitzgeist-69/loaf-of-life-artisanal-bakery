from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        choices=Review.RATING_CHOICES,
        coerce=int,
        widget=forms.RadioSelect,
        label='Rating (1 to 5)',
    )

    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
        }
