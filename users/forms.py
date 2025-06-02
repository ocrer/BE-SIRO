from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm,UserChangeForm
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.admin import UserAdmin
from django.contrib import admin
# Obtén el modelo de usuario personalizado
CustomUser = get_user_model()
# class CustomUserCreationForm(UserCreationForm):

#     class Meta:
#         model = CustomUser
#         fields = ("email",)

# class CustomUserCreationForm(UserCreationForm):
#     class Meta:
#         model = CustomUser
#         fields = ('username', 'email', 'direccion')
        



class CustomUserCreationForm(UserCreationForm):
    """
    Un formulario para crear nuevos usuarios. Incluye todos los campos requeridos,
    más uno repetido para la contraseña.
    """
    class Meta:
        model = CustomUser
        fields = ('email', 'dpi')  # Ajusta los campos según tu modelo
        field_classes = {'email': forms.EmailField, 'dpi': forms.CharField}

class CustomUserLoginForm(AuthenticationForm):
    """
    Formulario de autenticación para usuarios. Utiliza email en lugar de username.
    """
    username = forms.EmailField(widget=forms.TextInput(attrs={'autofocus': True}),
                                 label=_("Email"))
    password = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )

    class Meta:
        model = CustomUser
        fields = ['username', 'password']



class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('email', 'dpi')  
        


