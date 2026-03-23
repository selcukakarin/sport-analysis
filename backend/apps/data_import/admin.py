"""
Data import admin configuration.
"""
from django.contrib import admin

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


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ["name", "code"]
    search_fields = ["name", "code"]


@admin.register(League)
class LeagueAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "country", "tier", "is_active"]
    list_filter = ["country", "tier", "is_active"]
    search_fields = ["name", "code"]


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "start_year", "end_year"]
    ordering = ["-start_year"]


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ["name", "country"]
    list_filter = ["country"]
    search_fields = ["name"]


@admin.register(TeamAlias)
class TeamAliasAdmin(admin.ModelAdmin):
    list_display = ["alias", "team"]
    search_fields = ["alias", "team__name"]
    raw_id_fields = ["team"]


@admin.register(Bookmaker)
class BookmakerAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "is_active"]
    list_filter = ["is_active"]


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = [
        "date", "league", "home_team", "away_team",
        "full_time_home_goals", "full_time_away_goals", "full_time_result",
    ]
    list_filter = ["league", "season"]
    search_fields = ["home_team__name", "away_team__name", "referee"]
    raw_id_fields = ["home_team", "away_team", "league", "season"]
    date_hierarchy = "date"


@admin.register(MatchStatistics)
class MatchStatisticsAdmin(admin.ModelAdmin):
    list_display = ["match", "home_shots", "away_shots", "home_corners", "away_corners"]
    raw_id_fields = ["match"]


@admin.register(MatchOdds)
class MatchOddsAdmin(admin.ModelAdmin):
    list_display = [
        "match", "bookmaker", "market_type", "is_closing",
        "outcome_1", "outcome_x", "outcome_2",
    ]
    list_filter = ["market_type", "is_closing", "bookmaker"]
    raw_id_fields = ["match"]


@admin.register(MarketAggregate)
class MarketAggregateAdmin(admin.ModelAdmin):
    list_display = [
        "match", "market_type", "is_closing",
        "max_outcome_1", "avg_outcome_1", "num_bookmakers",
    ]
    list_filter = ["market_type", "is_closing"]
    raw_id_fields = ["match"]
