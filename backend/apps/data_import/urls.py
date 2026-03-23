"""
Data import URL configuration.

DRF router kullanarak ViewSet'leri URL'lere bağlar.
Tüm URL'ler /api/v1/ prefix'i altında config/urls.py'dan dahil edilir.
"""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.data_import.views import (
    BookmakerViewSet,
    CountryViewSet,
    LeagueViewSet,
    MatchViewSet,
    SeasonViewSet,
    TeamViewSet,
)

router = DefaultRouter()
router.register("countries", CountryViewSet, basename="country")
router.register("leagues", LeagueViewSet, basename="league")
router.register("seasons", SeasonViewSet, basename="season")
router.register("teams", TeamViewSet, basename="team")
router.register("bookmakers", BookmakerViewSet, basename="bookmaker")
router.register("matches", MatchViewSet, basename="match")

app_name = "data_import"

urlpatterns = [
    path("", include(router.urls)),
]
