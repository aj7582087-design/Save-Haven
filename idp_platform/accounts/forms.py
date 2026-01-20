from django import forms
from .models import Shelter

class HostApplicationForm(forms.ModelForm):
    class Meta:
        model = Shelter
        fields = [
            'city', 'quarter', 'address', 'capacity', 
            'description', 'phone_contact', 'image',
            'has_wifi', 'has_water', 'has_electricity'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }