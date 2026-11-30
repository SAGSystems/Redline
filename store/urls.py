from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.home, name="home"),
    path("catalogo/", views.catalog, name="catalog"),
    path("juego/<slug:slug>/", views.detail, name="detail"),
    path("carrito/", views.cart, name="cart"),
    path("carrito/agregar/<slug:slug>/", views.cart_add, name="cart_add"),
    path("carrito/quitar/<slug:slug>/", views.cart_remove, name="cart_remove"),
    path("carrito/pagar/", views.checkout, name="checkout"),
    path("biblioteca/", views.library, name="library"),
    path("perfil/", views.profile, name="profile"),
    path("logros/", views.achievements, name="achievements"),
    path("panel/juegos/nuevo/", views.game_create, name="game_create"),
    path("panel/juegos/<slug:slug>/eliminar/", views.game_delete, name="game_delete"),
    path("registro/", views.register, name="register"),
    path(
        "ingresar/",
        LoginView.as_view(
            template_name="form_page.html",
            authentication_form=LoginForm,
            extra_context={
                "title": "Iniciar sesión", "submit": "Ingresar",
                "alt_text": "¿No tienes cuenta?", "alt_label": "Regístrate",
                "alt_url": reverse_lazy("register"),
            },
        ),
        name="login",
    ),
    path("salir/", LogoutView.as_view(), name="logout"),
]
