from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


DEFAULT_GENRES = ["Acción", "RPG", "Aventura", "Carreras", "Estrategia"]
DEFAULT_PLATFORMS = ["PC", "PS5", "Xbox", "Switch"]


class Genre(models.Model):
    name = models.CharField("Nombre", max_length=40, unique=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "género"

    def __str__(self):
        return self.name


class Platform(models.Model):
    name = models.CharField("Nombre", max_length=40, unique=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "plataforma"

    def __str__(self):
        return self.name


class Game(models.Model):
    title = models.CharField("Título", max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField("Descripción")
    genres = models.ManyToManyField(Genre, verbose_name="Géneros", related_name="games")
    platforms = models.ManyToManyField(Platform, verbose_name="Plataformas", related_name="games")
    price = models.DecimalField("Precio", max_digits=7, decimal_places=2)
    rating = models.DecimalField(
        "Valoración (0-5)", max_digits=2, decimal_places=1, default=4.0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    cover = models.ImageField("Portada", upload_to="covers/", blank=True)
    featured = models.BooleanField("Destacado", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "juego"
            slug, n = base, 2
            while Game.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def genre_text(self):
        return ", ".join(g.name for g in self.genres.all())

    @property
    def platform_text(self):
        return " · ".join(p.name for p in self.platforms.all())

    @property
    def gradient(self):
        """Degradado rojo de la portada (varía el ángulo según el juego)."""
        angle = [160, 200, 135][(self.id or 0) % 3]
        return (
            f"background:linear-gradient({angle}deg,#e03a3f 0%,#4a0f1a 65%,#1a0a0d 100%)"
        )


class LibraryItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="library")
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    price_paid = models.DecimalField(max_digits=7, decimal_places=2)
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "game")
        ordering = ["-purchased_at"]

    def __str__(self):
        return f"{self.user} → {self.game}"


class UserAchievement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="achievements")
    code = models.CharField(max_length=40)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "code")

    def __str__(self):
        return f"{self.user} - {self.code}"
