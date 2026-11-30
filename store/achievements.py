from .models import Genre, LibraryItem, UserAchievement

ACHIEVEMENTS = [
    {"code": "first_purchase", "name": "Primera compra",
     "description": "Compra tu primer juego.", "check": lambda s: s["games"] >= 1},
    {"code": "collector", "name": "Coleccionista",
     "description": "Ten 3 juegos en tu biblioteca.", "check": lambda s: s["games"] >= 3},
    {"code": "big_collector", "name": "Gran coleccionista",
     "description": "Ten 5 juegos en tu biblioteca.", "check": lambda s: s["games"] >= 5},
    {"code": "versatile", "name": "Jugador versátil",
     "description": "Ten juegos de 3 géneros distintos.", "check": lambda s: s["genres"] >= 3},
]


def award_achievements(user):
    """Revisa las reglas y guarda los logros nuevos. Devuelve sus nombres."""
    items = LibraryItem.objects.filter(user=user)
    stats = {
        "games": items.count(),
        "genres": Genre.objects.filter(games__libraryitem__user=user).distinct().count(),
    }
    have = set(UserAchievement.objects.filter(user=user).values_list("code", flat=True))
    new = []
    for a in ACHIEVEMENTS:
        if a["code"] not in have and a["check"](stats):
            UserAchievement.objects.create(user=user, code=a["code"])
            new.append(a["name"])
    return new
