import math
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Max, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .achievements import ACHIEVEMENTS, award_achievements
from .forms import GameForm, ProfileForm, RegisterForm
from .models import Game, Genre, LibraryItem, Platform, UserAchievement


def _cart_ids(request):
    return request.session.get("cart", [])


def _is_admin(request):
    return request.user.is_authenticated and request.user.is_staff


def _block_admin(request):
    """Los administradores solo gestionan el catálogo: no compran."""
    if _is_admin(request):
        messages.info(request, "Los administradores no pueden comprar juegos.")
        return True
    return False


def _games():
    return Game.objects.prefetch_related("genres", "platforms")


# ---------- Catálogo ----------

def home(request):
    featured = _games().filter(featured=True).first() or _games().order_by("-rating").first()
    top = _games().order_by("-rating")[:4]
    return render(request, "home.html", {"featured": featured, "top": top})


def catalog(request):
    games = _games()
    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    platform = request.GET.get("platform", "")

    limit = Game.objects.aggregate(m=Max("price"))["m"] or 60
    limit = int(math.ceil(limit / 10) * 10)
    try:
        max_price = Decimal(request.GET.get("max_price", limit))
    except InvalidOperation:
        max_price = Decimal(limit)

    if q:
        games = games.filter(title__icontains=q)
    if genre:
        games = games.filter(genres__name=genre)
    if platform:
        games = games.filter(platforms__name=platform)
    games = games.filter(price__lte=max_price).distinct()

    return render(request, "catalog.html", {
        "games": games, "q": q, "genre": genre, "platform": platform,
        "max_price": int(max_price), "limit": limit,
        "genres": Genre.objects.values_list("name", flat=True),
        "platforms": Platform.objects.values_list("name", flat=True),
    })


def detail(request, slug):
    game = get_object_or_404(_games(), slug=slug)
    owned = request.user.is_authenticated and LibraryItem.objects.filter(user=request.user, game=game).exists()
    return render(request, "detail.html", {
        "game": game, "owned": owned, "in_cart": game.id in _cart_ids(request),
    })


# ---------- Carrito y compra simulada ----------

def cart(request):
    if _block_admin(request):
        return redirect("catalog")
    games = _games().filter(id__in=_cart_ids(request))
    total = games.aggregate(t=Sum("price"))["t"] or 0
    return render(request, "cart.html", {"games": games, "total": total})


@require_POST
def cart_add(request, slug):
    if _block_admin(request):
        return redirect("catalog")
    game = get_object_or_404(Game, slug=slug)
    if request.user.is_authenticated and LibraryItem.objects.filter(user=request.user, game=game).exists():
        messages.info(request, f"Ya tienes {game.title} en tu biblioteca.")
        return redirect("library")
    ids = _cart_ids(request)
    if game.id not in ids:
        ids.append(game.id)
    request.session["cart"] = ids
    messages.success(request, f"{game.title} se agregó al carrito.")
    return redirect("cart")


@require_POST
def cart_remove(request, slug):
    game = get_object_or_404(Game, slug=slug)
    request.session["cart"] = [i for i in _cart_ids(request) if i != game.id]
    return redirect("cart")


@login_required
@require_POST
def checkout(request):
    if _block_admin(request):
        return redirect("catalog")
    games = Game.objects.filter(id__in=_cart_ids(request))
    if not games:
        messages.error(request, "Tu carrito está vacío.")
        return redirect("cart")
    with transaction.atomic():
        for g in games:
            LibraryItem.objects.get_or_create(
                user=request.user, game=g, defaults={"price_paid": g.price}
            )
    request.session["cart"] = []
    messages.success(request, "¡Compra simulada realizada! Los juegos ya están en tu biblioteca.")
    for name in award_achievements(request.user):
        messages.success(request, f"🏆 Logro desbloqueado: {name}")
    return redirect("library")


# ---------- Usuario ----------

@login_required
def library(request):
    items = LibraryItem.objects.filter(user=request.user).select_related("game").prefetch_related("game__genres", "game__platforms")
    return render(request, "library.html", {"items": items})


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perfil actualizado.")
        return redirect("profile")
    items = LibraryItem.objects.filter(user=request.user)
    return render(request, "profile.html", {
        "form": form,
        "games_count": items.count(),
        "spent": items.aggregate(t=Sum("price_paid"))["t"] or 0,
        "achievements_count": UserAchievement.objects.filter(user=request.user).count(),
    })


@login_required
def achievements(request):
    earned = {a.code: a.earned_at for a in UserAchievement.objects.filter(user=request.user)}
    rows = [
        {"name": a["name"], "description": a["description"], "earned_at": earned.get(a["code"])}
        for a in ACHIEVEMENTS
    ]
    return render(request, "achievements.html", {"rows": rows, "earned_count": len(earned)})


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"¡Bienvenido, {user.username}!")
        return redirect("home")
    return render(request, "form_page.html", {
        "form": form, "title": "Crear cuenta", "submit": "Registrarme",
        "alt_text": "¿Ya tienes cuenta?", "alt_label": "Inicia sesión", "alt_url": "/ingresar/",
    })


# ---------- Administrador ----------

@user_passes_test(lambda u: u.is_staff, login_url="login")
def game_create(request):
    form = GameForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        game = form.save()
        messages.success(request, f"{game.title} se agregó al catálogo.")
        return redirect("detail", slug=game.slug)
    return render(request, "form_page.html", {
        "form": form, "title": "Agregar juego al catálogo", "submit": "Guardar juego",
        "multipart": True, "wide": True,
    })


@user_passes_test(lambda u: u.is_staff, login_url="login")
@require_POST
def game_delete(request, slug):
    game = get_object_or_404(Game, slug=slug)
    title = game.title
    game.delete()
    messages.success(request, f"{title} se eliminó del catálogo.")
    return redirect("catalog")
