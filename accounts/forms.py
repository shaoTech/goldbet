
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User



from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):

    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your phone number',
            'class': 'form-control'
        })
    )

    class Meta:
        model = User
        fields = ('phone', 'password1', 'password2')
