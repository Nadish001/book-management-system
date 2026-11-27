from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import *


class Registerform(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email']


class Profileform(forms.ModelForm):
    class Meta:
        model = Profile
        exclude = ['user']
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Tell us a little about yourself...',
                'rows': 3,
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        phone = cleaned_data.get('phone')
        if phone is not None and len(str(phone)) != 10:
            raise forms.ValidationError("Phone number must be exactly 10 digits.")
        return cleaned_data


class Authorform(forms.ModelForm):
    class Meta:
        model = Author
        fields = "__all__"


class Bookform(forms.ModelForm):
    class Meta:
        model = Books
        fields = "__all__"


class BorrowForm(forms.ModelForm):
    class Meta:
        model = Borrow
        fields = ['due_date']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }