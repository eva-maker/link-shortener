from typing import Any

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from .models import ShortLink


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label="Email")

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        del self.fields["password2"]

    def clean_password1(self) -> str:
        password = self.cleaned_data.get("password1")
        validate_password(password)
        return password


    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
 


class UpdateUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "email"]


class ShortLinkForm(forms.ModelForm):
    
    def clean_short_code(self) -> str:
        code = self.cleaned_data["short_code"]
        if ShortLink.objects.filter(
            short_code=code
        ).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This short code is already taken!")
        return code


    class Meta:
        model = ShortLink
        fields = ["original_url", "short_code"]
        labels = {
            "original_url": "Long link",
            "short_code": "Short name",
        }
