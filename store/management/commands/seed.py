from decimal import Decimal

from django.core.management.base import BaseCommand

from store.models import DEFAULT_GENRES, DEFAULT_PLATFORMS, Game, Genre, Platform

GAMES = [
    ("Riftborne", "Acción", "PC", "59.99", "4.7", True,
     "Acción frenética entre dimensiones. Abre grietas en el mundo y combate contra criaturas imposibles."),
    ("Night Circuit", "Carreras", "PS5", "39.99", "4.4", False,
     "Carreras callejeras nocturnas en una ciudad de neón. Personaliza tu auto y domina cada curva."),
    ("Ember Realm", "RPG", "PC", "49.99", "4.8", False,
     "Un mundo abierto de reinos en guerra. Decide tu destino con cientos de misiones."),
    ("Last Bastion", "Estrategia", "PC", "29.99", "4.3", False,
     "Defiende la última fortaleza de la humanidad con tácticas, recursos y mucha paciencia."),
    ("Pixel Rush", "Aventura", "Switch", "19.99", "4.5", False,
     "Una aventura retro llena de plataformas, secretos y jefes memorables."),
    ("Crimson Squad", "Acción", "Xbox", "44.99", "4.2", False,
     "Shooter cooperativo por escuadrones. Coordina a tu equipo para completar misiones de élite."),
    ("Shadow Keep", "RPG", "PS5", "54.99", "4.6", False,
     "Explora un castillo maldito, enfrenta jefes colosales y descubre la historia que esconde."),
    ("Turbo Drift", "Carreras", "Xbox", "24.99", "4.0", False,
     "Derrapes extremos en pistas de montaña. Gana puntos con cada curva al límite."),
    ("Iron Tactics", "Estrategia", "Switch", "34.99", "4.1", False,
     "Estrategia por turnos con unidades blindadas. Planea cada movimiento antes de atacar."),
]


class Command(BaseCommand):
    help = "Carga juegos de ejemplo en la base de datos"

    def handle(self, *args, **options):
        for name in DEFAULT_GENRES:
            Genre.objects.get_or_create(name=name)
        for name in DEFAULT_PLATFORMS:
            Platform.objects.get_or_create(name=name)
        for title, genre, platform, price, rating, featured, desc in GAMES:
            game, created = Game.objects.get_or_create(title=title, defaults=dict(
                price=Decimal(price), rating=Decimal(rating), featured=featured, description=desc,
            ))
            if created:
                game.genres.add(Genre.objects.get(name=genre))
                game.platforms.add(Platform.objects.get(name=platform))
        self.stdout.write(self.style.SUCCESS(f"Listo: {Game.objects.count()} juegos en el catálogo."))
