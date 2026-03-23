"""
Data import serializers.

Her resource için List (hafif) ve Detail (tam) serializer ayrımı yapılır.
Yazma işlemleri şu an yok (veri import ile doluyor), sadece okuma serializer'ları.
"""
from __future__ import annotations

from rest_framework import serializers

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
    TeamAlias,
)


# ---------------------------------------------------------------------------
# Country
# ---------------------------------------------------------------------------


class CountrySerializer(serializers.ModelSerializer):
    """Ülke serializer'ı (liste ve detay aynı)."""

    class Meta:
        model = Country
        fields = ["id", "name", "code"]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# League
# ---------------------------------------------------------------------------


class LeagueListSerializer(serializers.ModelSerializer):
    """Lig liste serializer'ı — hafif, sadece temel bilgiler."""

    country_name = serializers.CharField(source="country.name", read_only=True)
    country_code = serializers.CharField(source="country.code", read_only=True)

    class Meta:
        model = League
        fields = [
            "id",
            "name",
            "code",
            "tier",
            "is_active",
            "country_name",
            "country_code",
        ]
        read_only_fields = fields


class LeagueDetailSerializer(serializers.ModelSerializer):
    """Lig detay serializer'ı — ülke bilgisi nested."""

    country = CountrySerializer(read_only=True)

    class Meta:
        model = League
        fields = [
            "id",
            "name",
            "code",
            "tier",
            "is_active",
            "country",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Season
# ---------------------------------------------------------------------------


class SeasonSerializer(serializers.ModelSerializer):
    """Sezon serializer'ı (liste ve detay aynı)."""

    class Meta:
        model = Season
        fields = ["id", "name", "code", "start_year", "end_year"]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Team
# ---------------------------------------------------------------------------


class TeamAliasSerializer(serializers.ModelSerializer):
    """Takım alias serializer'ı."""

    class Meta:
        model = TeamAlias
        fields = ["id", "alias"]
        read_only_fields = fields


class TeamListSerializer(serializers.ModelSerializer):
    """Takım liste serializer'ı — hafif."""

    country_name = serializers.CharField(
        source="country.name", read_only=True, default=None
    )

    class Meta:
        model = Team
        fields = ["id", "name", "country_name"]
        read_only_fields = fields


class TeamDetailSerializer(serializers.ModelSerializer):
    """Takım detay serializer'ı — alias'larla birlikte."""

    country = CountrySerializer(read_only=True)
    aliases = TeamAliasSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = [
            "id",
            "name",
            "country",
            "aliases",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Bookmaker
# ---------------------------------------------------------------------------


class BookmakerSerializer(serializers.ModelSerializer):
    """Bahis şirketi serializer'ı (liste ve detay aynı)."""

    class Meta:
        model = Bookmaker
        fields = ["id", "name", "code", "is_active"]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# MatchStatistics (nested in Match detail)
# ---------------------------------------------------------------------------


class MatchStatisticsSerializer(serializers.ModelSerializer):
    """Maç istatistikleri serializer'ı (maç detayında gömülü)."""

    class Meta:
        model = MatchStatistics
        fields = [
            "home_shots",
            "away_shots",
            "home_shots_on_target",
            "away_shots_on_target",
            "home_corners",
            "away_corners",
            "home_fouls",
            "away_fouls",
            "home_yellow_cards",
            "away_yellow_cards",
            "home_red_cards",
            "away_red_cards",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# MatchOdds (nested in Match detail)
# ---------------------------------------------------------------------------


class MatchOddsSerializer(serializers.ModelSerializer):
    """Maç oranları serializer'ı (maç detayında gömülü)."""

    bookmaker_name = serializers.CharField(source="bookmaker.name", read_only=True)
    bookmaker_code = serializers.CharField(source="bookmaker.code", read_only=True)

    class Meta:
        model = MatchOdds
        fields = [
            "bookmaker_name",
            "bookmaker_code",
            "market_type",
            "is_closing",
            "outcome_1",
            "outcome_x",
            "outcome_2",
            "handicap_value",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# MarketAggregate (nested in Match detail)
# ---------------------------------------------------------------------------


class MarketAggregateSerializer(serializers.ModelSerializer):
    """Market toplu istatistik serializer'ı (maç detayında gömülü)."""

    class Meta:
        model = MarketAggregate
        fields = [
            "market_type",
            "is_closing",
            "max_outcome_1",
            "max_outcome_x",
            "max_outcome_2",
            "avg_outcome_1",
            "avg_outcome_x",
            "avg_outcome_2",
            "num_bookmakers",
            "handicap_value",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Match
# ---------------------------------------------------------------------------


class MatchListSerializer(serializers.ModelSerializer):
    """Maç liste serializer'ı — hafif, sadece temel bilgiler."""

    league_name = serializers.CharField(source="league.name", read_only=True)
    league_code = serializers.CharField(source="league.code", read_only=True)
    season_name = serializers.CharField(source="season.name", read_only=True)
    home_team_name = serializers.CharField(source="home_team.name", read_only=True)
    away_team_name = serializers.CharField(source="away_team.name", read_only=True)
    score = serializers.CharField(read_only=True)

    class Meta:
        model = Match
        fields = [
            "id",
            "date",
            "time",
            "league_name",
            "league_code",
            "season_name",
            "home_team_name",
            "away_team_name",
            "full_time_home_goals",
            "full_time_away_goals",
            "full_time_result",
            "half_time_home_goals",
            "half_time_away_goals",
            "half_time_result",
            "score",
        ]
        read_only_fields = fields


class MatchDetailSerializer(serializers.ModelSerializer):
    """Maç detay serializer'ı — tüm ilişkili verilerle birlikte."""

    league = LeagueListSerializer(read_only=True)
    season = SeasonSerializer(read_only=True)
    home_team = TeamListSerializer(read_only=True)
    away_team = TeamListSerializer(read_only=True)
    statistics = MatchStatisticsSerializer(read_only=True)
    odds = MatchOddsSerializer(many=True, read_only=True)
    market_aggregates = MarketAggregateSerializer(many=True, read_only=True)
    score = serializers.CharField(read_only=True)
    referee = serializers.CharField(read_only=True)

    class Meta:
        model = Match
        fields = [
            "id",
            "date",
            "time",
            "league",
            "season",
            "home_team",
            "away_team",
            "full_time_home_goals",
            "full_time_away_goals",
            "full_time_result",
            "half_time_home_goals",
            "half_time_away_goals",
            "half_time_result",
            "score",
            "referee",
            "statistics",
            "odds",
            "market_aggregates",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields
