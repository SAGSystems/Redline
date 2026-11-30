from django.contrib import admin

from .models import Game, Genre, LibraryItem, Platform, UserAchievement

admin.site.site_header = "REDLINE · Administración"
admin.site.site_title = "Redline Admin"
admin.site.index_title = "Panel de administración"


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("title", "generos", "plataformas", "price", "rating", "featured")
    list_filter = ("genres", "platforms", "featured")
    search_fields = ("title",)
    filter_horizontal = ("genres", "platforms")

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("genres", "platforms")

    @admin.display(description="Géneros")
    def generos(self, obj):
        return obj.genre_text

    @admin.display(description="Plataformas")
    def plataformas(self, obj):
        return obj.platform_text


admin.site.register(Genre)
admin.site.register(Platform)
admin.site.register(LibraryItem)
admin.site.register(UserAchievement)
