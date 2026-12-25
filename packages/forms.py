from django import forms
from .models import TourPackage, PackageImage, Enquiry, PackagePricing, PackageFAQ

class TourPackageForm(forms.ModelForm):
    class Meta:
        model = TourPackage
        fields = [
            'title', 'slug', 'duration_nights', 'duration_days',
            'short_description',
            'itinerary', 'inclusions', 'exclusions',
            'poster_image', 'alt_text',
        ]

class PackageImageForm(forms.ModelForm):
    class Meta:
        model = PackageImage
        fields = ['image', 'caption']

from .models import TourPackage, PackageImage, Enquiry

class PricingImportForm(forms.Form):
    excel_file = forms.FileField(label='Pricing Excel (.xlsx)')

class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ['full_name', 'phone', 'email', 'travel_date', 'city',
                   'special_request', 'occupancy_type', 'group_size', 'hotel_category',
                   'travel_mode', 'price_per_person', 'total_price']
        widgets = {
            'travel_date': forms.DateInput(attrs={'type': 'date'}),
            'occupancy_type': forms.HiddenInput(),
            'group_size': forms.HiddenInput(),
            'hotel_category': forms.HiddenInput(),
            'travel_mode': forms.HiddenInput(),
            'price_per_person': forms.HiddenInput(),
            'total_price': forms.HiddenInput(),
        }

class PackageFAQForm(forms.ModelForm):
    class Meta:
        model = PackageFAQ
        fields = ['question', 'answer', 'order']