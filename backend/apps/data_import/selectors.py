"""
Data import selectors (query layer).

Tüm karmaşık ORM sorguları bu modülde tanımlanır.
View'lar ve servisler bu selector'ları kullanarak veritabanı sorgularını çalıştırır.
"""
from __future__ import annotations

from django.db.models import (
    Count,
    F,
    Prefetch,
    Q,
    QuerySet,
)

from apps.data_import.models import (
    Bookmaker,
    Country,
    League,
    MarketAggregate,
    Match,
    MatchOdds,
    MatchStatistics,
    Season,
    Team,
)


# ---------------------------------------------------------------------------
# Country selectors
# ---------------------------------------------------------------------------


class CountrySelector:
    """Ülke sorguları."""

    @staticmethod
    def get_list() -> QuerySet[Country]:
        """Tüm ülkeleri döner."""
        return Country.objects.all()

    @staticmethod
    def get_by_id(*, country_id: int) -> Country:
        """Tek bir ülkeyi ID ile döner."""
        return Country.objects.get(id=country_id)


# ---------------------------------------------------------------------------
# League selectors
# ---------------------------------------------------------------------------


class LeagueSelector:
    """Lig sorguları."""

    @staticmethod
    def get_list(
        *,
        country_id: int | None = None,
        is_active: bool | None = None,
    ) -> QuerySet[League]:
        """Lig listesini döner, opsiyonel filtrelerle.

        Args:
            country_id: Ülkeye göre filtrele.
            is_active: Aktiflik durumuna göre filtrele.
        """
        qs = League.objects.select_related("country").all()

        if country_id is not None:
            qs = qs.filter(country_id=country_id)
        if is_active is not None:
            qs = qs.filter(is_active=is_active)

        return qs

    @staticmethod
    def get_by_id(*, league_id: int) -> League:
        """Tek bir ligi ID ile döner (ülke bilgisiyle)."""
        return League.objects.select_related("country").get(id=league_id)


# ---------------------------------------------------------------------------
# Season selectors
# ---------------------------------------------------------------------------


class SeasonSelector:
    """Sezon sorguları."""

    @staticmethod
    def get_list() -> QuerySet[Season]:
        """Tüm sezonları döner (yeniden eskiye)."""
        return Season.objects.all()

    @staticmethod
    def get_by_id(*, season_id: int) -> Season:
        """Tek bir sezonu ID ile döner."""
        return Season.objects.get(id=season_id)


# ---------------------------------------------------------------------------
# Team selectors
# ---------------------------------------------------------------------------


class TeamSelector:
    """Takım sorguları."""

    @staticmethod
    def get_list(
        *,
        country_id: int | None = None,
        search: str | None = None,
    ) -> QuerySet[Team]:
        """Takım listesini döner.

        Args:
            country_id: Ülkeye göre filtrele.
            search: Takım adında arama yap.
        """
        qs = Team.objects.select_related("country").all()

        if country_id is not None:
            qs = qs.filter(country_id=country_id)
        if search:
            qs = qs.filter(
                Q(name__icontains=search)
                | Q(aliases__alias__icontains=search)
            ).distinct()

        return qs

    @staticmethod
    def get_by_id(*, team_id: int) -> Team:
        """Tek bir takımı ID ile döner (ülke ve alias'larıyla)."""
        return (
            Team.objects
            .select_related("country")
            .prefetch_related("aliases")
            .get(id=team_id)
        )


# ---------------------------------------------------------------------------
# Bookmaker selectors
# ---------------------------------------------------------------------------


class BookmakerSelector:
    """Bahis şirketi sorguları."""

    @staticmethod
    def get_list(*, is_active: bool | None = None) -> QuerySet[Bookmaker]:
        """Bahis şirketi listesini döner."""
        qs = Bookmaker.objects.all()

        if is_active is not None:
            qs = qs.filter(is_active=is_active)

        return qs

    @staticmethod
    def get_by_id(*, bookmaker_id: int) -> Bookmaker:
        """Tek bir bahis şirketini ID ile döner."""
        return Bookmaker.objects.get(id=bookmaker_id)


# ---------------------------------------------------------------------------
# Match selectors
# ---------------------------------------------------------------------------


class MatchSelector:
    """Maç sorguları."""

    @staticmethod
    def get_list(
        *,
        league_id: int | None = None,
        season_id: int | None = None,
        team_id: int | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> QuerySet[Match]:
        """Maç listesini döner, opsiyonel filtrelerle.

        Args:
            league_id: Lige göre filtrele.
            season_id: Sezona göre filtrele.
            team_id: Takıma göre filtrele (ev sahibi veya deplasman).
            date_from: Başlangıç tarihi (YYYY-MM-DD).
            date_to: Bitiş tarihi (YYYY-MM-DD).
        """
        qs = (
            Match.objects
            .select_related(
                "league",
                "league__country",
                "season",
                "home_team",
                "away_team",
            )
            .all()
        )

        if league_id is not None:
            qs = qs.filter(league_id=league_id)
        if season_id is not None:
            qs = qs.filter(season_id=season_id)
        if team_id is not None:
            qs = qs.filter(Q(home_team_id=team_id) | Q(away_team_id=team_id))
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)

        return qs

    @staticmethod
    def get_by_id(*, match_id: int) -> Match:
        """Tek bir maçı tüm ilişkili verileriyle döner.

        İstatistikler, oranlar ve market aggregate'leri dahil edilir.
        """
        return (
            Match.objects
            .select_related(
                "league",
                "league__country",
                "season",
                "home_team",
                "away_team",
                "statistics",
            )
            .prefetch_related(
                Prefetch(
                    "odds",
                    queryset=MatchOdds.objects.select_related("bookmaker").order_by(
                        "market_type", "is_closing", "bookmaker__name"
                    ),
                ),
                Prefetch(
                    "market_aggregates",
                    queryset=MarketAggregate.objects.order_by(
                        "market_type", "is_closing"
                    ),
                ),
            )
            .get(id=match_id)
        )
