from django import forms
from .models import Products_user

class addproductForm(forms.ModelForm):
    class Meta:
        model = Products_user
        fields = ['user','name', 'category','price', 'location', 'Mobile_no', 'description', 'image']