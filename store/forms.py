from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Game

INPUT = (
    "w-full rounded-xl bg-[#170a0d] border border-white/10 px-4 py-2.5 text-sm "
    "text-white placeholder-white/40 focus:outline-none focus:border-[#e0343c]"
)


class StyledMixin:
    """Le pone las clases de Tailwind a todos los campos."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            if isinstance(f.widget, (forms.CheckboxInput, forms.CheckboxSelectMultiple)):
                f.widget.attrs["class"] = "h-4 w-4 accent-[#e0343c]"
            elif isinstance(f.widget, forms.ClearableFileInput):
                f.widget.attrs["class"] = "text-sm text-white/70"
            else:
                f.widget.attrs["class"] = INPUT


class LoginForm(StyledMixin, AuthenticationForm):
    pass


class RegisterForm(StyledMixin, UserCreationForm):
    email = forms.EmailField(label="Correo electrónico")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class ProfileForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {"first_name": "Nombre", "last_name": "Apellido", "email": "Correo electrónico"}


class GameForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Game
        fields = ("title", "description", "genres", "platforms", "price", "rating", "cover", "featured")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "genres": forms.CheckboxSelectMultiple,
            "platforms": forms.CheckboxSelectMultiple,
        }
