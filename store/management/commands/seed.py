from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from store.models import DEFAULT_GENRES, DEFAULT_PLATFORMS, Game, Genre, Platform

# Carpeta (dentro del proyecto, sí se sube a GitHub) donde están las portadas originales
COVERS_DIR = Path(__file__).resolve().parents[2] / "seed_covers"

# Juegos de ejemplo anteriores: se eliminan para reemplazarlos por los nuevos
OLD_TITLES = [
    "Riftborne", "Night Circuit", "Ember Realm", "Last Bastion", "Pixel Rush",
    "Crimson Squad", "Shadow Keep", "Turbo Drift", "Iron Tactics",
]

# (título, géneros, plataformas, precio, valoración, destacado, descripción, archivo de portada)
GAMES = [
    ("Minecraft", ["Aventura", "Supervivencia"], ["PC", "PS5", "Xbox", "Switch"], "29.99", "4.8", True,
     "Construye, explora y sobrevive en un mundo infinito de bloques. Juega solo o con amigos.", "minecraft.jpg"),
    ("Fortnite", ["Acción", "Shooter"], ["PC", "PS5", "Xbox", "Switch"], "0.00", "4.3", False,
     "Battle royale gratuito: aterriza, construye y sé el último en pie.", "fortnite.jpg"),
    ("Fall Guys", ["Aventura"], ["PC", "PS5", "Xbox", "Switch"], "0.00", "4.2", False,
     "Carreras caóticas y divertidas entre decenas de jugadores. Esquiva obstáculos y llega a la corona.", "fall-guys.jpg"),
    ("Among Us", ["Estrategia"], ["PC", "PS5", "Xbox", "Switch"], "4.99", "4.4", False,
     "Descubre al impostor en la nave antes de que sabotee a toda la tripulación.", "among-us.jpg"),
    ("Shadow Fight 4", ["Acción"], ["PC"], "9.99", "4.1", False,
     "Combates de sombras, armas legendarias y duelos espectaculares.", "shadow-fight-4.jpg"),
    ("GTA 6", ["Acción", "Aventura"], ["PS5", "Xbox"], "69.99", "4.9", True,
     "Mundo abierto lleno de crimen, ciudades vibrantes y misiones sin límites.", "gta-6.jpg"),
    ("Call of Duty: Warzone", ["Acción", "Shooter"], ["PC", "PS5", "Xbox"], "0.00", "4.2", False,
     "Battle royale táctico con grandes mapas, escuadrones y combates intensos.", "call-of-duty-warzone.jpg"),
    ("GTA 5", ["Acción", "Aventura"], ["PC", "PS5", "Xbox"], "29.99", "4.7", False,
     "Tres protagonistas, un mundo abierto enorme y atracos inolvidables.", "gta-5.jpg"),
    ("Cyberpunk 2077", ["RPG", "Acción"], ["PC", "PS5", "Xbox"], "39.99", "4.5", False,
     "RPG de mundo abierto en Night City: implantes, decisiones y una historia futurista.", "cyberpunk-2077.jpg"),
    ("FIFA", ["Deportes"], ["PC", "PS5", "Xbox", "Switch"], "59.99", "4.0", False,
     "Fútbol con equipos, ligas y modos online para competir con tus amigos.", "fifa.jpg"),
    ("Valorant", ["Shooter", "Estrategia"], ["PC"], "0.00", "4.4", False,
     "Shooter táctico 5 contra 5 con agentes y habilidades únicas.", "valorant.jpg"),
    ("Genshin Impact", ["RPG", "Aventura"], ["PC", "PS5"], "0.00", "4.5", False,
     "RPG de mundo abierto: explora Teyvat, combina elementos y forma tu equipo.", "genshin-impact.jpg"),
]


class Command(BaseCommand):
    help = "Reemplaza los juegos de ejemplo por el catálogo nuevo, con sus portadas"

    def handle(self, *args, **options):
        for name in DEFAULT_GENRES:
            Genre.objects.get_or_create(name=name)
        for name in DEFAULT_PLATFORMS:
            Platform.objects.get_or_create(name=name)

        # 1) Quitar los juegos viejos (si no existen, no pasa nada)
        Game.objects.filter(title__in=OLD_TITLES).delete()

        # 2) Crear los nuevos (get_or_create por título: correr el comando otra vez no duplica)
        for title, genres, platforms, price, rating, featured, desc, cover in GAMES:
            game, created = Game.objects.get_or_create(title=title, defaults=dict(
                price=Decimal(price), rating=Decimal(rating), featured=featured, description=desc,
            ))
            if created:
                for g in genres:
                    # get_or_create: si el género (Shooter, Deportes...) no existe, lo crea
                    game.genres.add(Genre.objects.get_or_create(name=g)[0])
                for pl in platforms:
                    game.platforms.add(Platform.objects.get(name=pl))

            # 3) Portada: solo si el juego no tiene y existe el archivo.
            #    cover.save() copia la imagen a media/covers/ y la guarda en la base de datos.
            path = COVERS_DIR / cover if cover else None
            if path and path.exists() and not game.cover:
                with open(path, "rb") as f:
                    game.cover.save(path.name, File(f), save=True)

        self.stdout.write(self.style.SUCCESS(f"Listo: {Game.objects.count()} juegos en el catálogo."))
