# Adapted from Code Institute's Boutique Ado walkthrough
from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .widgets import CustomClearableFileInput
from .models import Product, Category, ProductVariant


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = ('category', 'sku', 'name', 'description', 'allergens',
                  'image')
        labels = {
            'sku': 'Product code (optional)',
        }
        help_texts = {
            'sku': ('A short code for the whole product, e.g. BRD-OLIV. '
                    'Each size has its own SKU in the table below.'),
        }

    image = forms.ImageField(
        label='Image', required=False, widget=CustomClearableFileInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        categories = Category.objects.all()
        friendly_names = [(c.id, c.get_friendly_name()) for c in categories]

        self.fields['category'].choices = friendly_names
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'border-black rounded-0'


class BaseVariantFormSet(BaseInlineFormSet):
    def clean(self):
        """Stop the same size being added twice to one product."""
        super().clean()
        sizes = []
        for form in self.forms:
            if not form.cleaned_data or form.cleaned_data.get('DELETE'):
                continue
            size = form.cleaned_data.get('size_label')
            if size in sizes:
                raise forms.ValidationError(
                    'Each size can only be added once.')
            sizes.append(size)


def variant_formset(extra):
    """A set of size forms (size, price, SKU) for one product."""
    return inlineformset_factory(
        Product,
        ProductVariant,
        formset=BaseVariantFormSet,
        fields=('size_label', 'price', 'sku'),
        widgets={
            'size_label': forms.Select(
                attrs={'class': 'form-control rounded-0'}),
            'price': forms.NumberInput(
                attrs={'class': 'form-control rounded-0', 'step': '0.01',
                       'min': '0.01'}),
            'sku': forms.TextInput(
                attrs={'class': 'form-control rounded-0',
                       'placeholder': 'e.g. BRD-OLIV-HALF'}),
        },
        extra=extra,
        min_num=1,
        validate_min=True,
        can_delete=True,
    )
