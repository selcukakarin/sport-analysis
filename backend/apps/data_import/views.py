"""
Data import views.

ViewSet'ler Selector pattern'i kullanarak veritabanı sorgularını çalıştırır.
Tüm endpoint'ler read-only (veri import pipeline'ı ayrı yönetiliyor).
"""
from __future__ import annotations

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter

from apps.core.pagination import StandardPagination
from apps.data_import.selectors import (
    BookmakerSelector,
    CountrySelector,
    LeagueSelector,
    MatchSelector,
    SeasonSelector,
    TeamSelector,
)
from apps.data_import.serializers import (
    BookmakerSerializer,
    CountrySerializer,
    LeagueDetailSerializer,
    LeagueListSerializer,
    MatchDetailSerializer,
    MatchListSerializer,
    SeasonSerializer,
    TeamDetailSerializer,
    TeamListSerializer,
)


# ---------------------------------------------------------------------------
# Country
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        summary="Ülkeleri listele",
        tags=["countries"],
    ),
    retrieve=extend_schema(
        summary="Ülke detayı",
        tags=["countries"],
    ),
)
class CountryViewSet(ViewSet):
    """Ülke API endpoint'leri (read-only)."""

    permission_classes = [AllowAny]

    def list(self, request) -> Response:
        countries = CountrySelector.get_list()
        serializer = CountrySerializer(countries, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk: int = None) -> Response:
        try:
            country = CountrySelector.get_by_id(country_id=int(pk))
        except Exception:
            return Response(
                {"status": "error", "message": "Ülke bulunamadı.", "code": "NOT_FOUND"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = CountrySerializer(country)
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# League
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        summary="Ligleri listele",
        tags=["leagues"],
        parameters=[
            OpenApiParameter(name="country_id", type=int, required=False, description="Ülke ID'sine göre filtrele"),
            OpenApiParameter(name="is_active", type=bool, required=False, description="Aktiflik durumuna göre filtrele"),
        ],
    ),
    retrieve=extend_schema(
        summary="Lig detayı",
        tags=["leagues"],
    ),
)
class LeagueViewSet(ViewSet):
    """Lig API endpoint'leri (read-only)."""

    permission_classes = [AllowAny]

    def list(self, request) -> Response:
        country_id = request.query_params.get("country_id")
        is_active = request.query_params.get("is_active")

        leagues = LeagueSelector.get_list(
            country_id=int(country_id) if country_id else None,
            is_active=is_active.lower() == "true" if is_active else None,
        )
        serializer = LeagueListSerializer(leagues, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk: int = None) -> Response:
        try:
            league = LeagueSelector.get_by_id(league_id=int(pk))
        except Exception:
            return Response(
                {"status": "error", "message": "Lig bulunamadı.", "code": "NOT_FOUND"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = LeagueDetailSerializer(league)
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# Season
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        summary="Sezonları listele",
        tags=["seasons"],
    ),
    retrieve=extend_schema(
        summary="Sezon detayı",
        tags=["seasons"],
    ),
)
class SeasonViewSet(ViewSet):
    """Sezon API endpoint'leri (read-only)."""

    permission_classes = [AllowAny]

    def list(self, request) -> Response:
        seasons = SeasonSelector.get_list()
        serializer = SeasonSerializer(seasons, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk: int = None) -> Response:
        try:
            season = SeasonSelector.get_by_id(season_id=int(pk))
        except Exception:
            return Response(
                {"status": "error", "message": "Sezon bulunamadı.", "code": "NOT_FOUND"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = SeasonSerializer(season)
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# Team
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        summary="Takımları listele",
        tags=["teams"],
        parameters=[
            OpenApiParameter(name="country_id", type=int, required=False, description="Ülke ID'sine göre filtrele"),
            OpenApiParameter(name="search", type=str, required=False, description="Takım adında arama"),
        ],
    ),
    retrieve=extend_schema(
        summary="Takım detayı",
        tags=["teams"],
    ),
)
class TeamViewSet(ViewSet):
    """Takım API endpoint'leri (read-only)."""

    permission_classes = [AllowAny]

    def list(self, request) -> Response:
        country_id = request.query_params.get("country_id")
        search = request.query_params.get("search")

        teams = TeamSelector.get_list(
            country_id=int(country_id) if country_id else None,
            search=search,
        )

        paginator = StandardPagination()
        page = paginator.paginate_queryset(teams, request)
        serializer = TeamListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request, pk: int = None) -> Response:
        try:
            team = TeamSelector.get_by_id(team_id=int(pk))
        except Exception:
            return Response(
                {"status": "error", "message": "Takım bulunamadı.", "code": "NOT_FOUND"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = TeamDetailSerializer(team)
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# Bookmaker
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        summary="Bahis şirketlerini listele",
        tags=["bookmakers"],
        parameters=[
            OpenApiParameter(name="is_active", type=bool, required=False, description="Aktiflik durumuna göre filtrele"),
        ],
    ),
    retrieve=extend_schema(
        summary="Bahis şirketi detayı",
        tags=["bookmakers"],
    ),
)
class BookmakerViewSet(ViewSet):
    """Bahis şirketi API endpoint'leri (read-only)."""

    permission_classes = [AllowAny]

    def list(self, request) -> Response:
        is_active = request.query_params.get("is_active")

        bookmakers = BookmakerSelector.get_list(
            is_active=is_active.lower() == "true" if is_active else None,
        )
        serializer = BookmakerSerializer(bookmakers, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk: int = None) -> Response:
        try:
            bookmaker = BookmakerSelector.get_by_id(bookmaker_id=int(pk))
        except Exception:
            return Response(
                {"status": "error", "message": "Bahis şirketi bulunamadı.", "code": "NOT_FOUND"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BookmakerSerializer(bookmaker)
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# Match
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        summary="Maçları listele",
        tags=["matches"],
        parameters=[
            OpenApiParameter(name="league_id", type=int, required=False, description="Lig ID'sine göre filtrele"),
            OpenApiParameter(name="season_id", type=int, required=False, description="Sezon ID'sine göre filtrele"),
            OpenApiParameter(name="team_id", type=int, required=False, description="Takım ID'sine göre filtrele (ev/deplasman)"),
            OpenApiParameter(name="date_from", type=str, required=False, description="Başlangıç tarihi (YYYY-MM-DD)"),
            OpenApiParameter(name="date_to", type=str, required=False, description="Bitiş tarihi (YYYY-MM-DD)"),
        ],
    ),
    retrieve=extend_schema(
        summary="Maç detayı (istatistik, oranlar, aggregate'ler dahil)",
        tags=["matches"],
    ),
)
class MatchViewSet(ViewSet):
    """Maç API endpoint'leri (read-only).

    Liste: Hafif veri (skor, takımlar, lig, sezon).
    Detay: Tam veri (istatistikler, bahis oranları, market aggregate'leri dahil).
    """

    permission_classes = [AllowAny]

    def list(self, request) -> Response:
        league_id = request.query_params.get("league_id")
        season_id = request.query_params.get("season_id")
        team_id = request.query_params.get("team_id")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")

        matches = MatchSelector.get_list(
            league_id=int(league_id) if league_id else None,
            season_id=int(season_id) if season_id else None,
            team_id=int(team_id) if team_id else None,
            date_from=date_from,
            date_to=date_to,
        )

        paginator = StandardPagination()
        page = paginator.paginate_queryset(matches, request)
        serializer = MatchListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request, pk: int = None) -> Response:
        try:
            match = MatchSelector.get_by_id(match_id=int(pk))
        except Exception:
            return Response(
                {"status": "error", "message": "Maç bulunamadı.", "code": "NOT_FOUND"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = MatchDetailSerializer(match)
        return Response(serializer.data)
