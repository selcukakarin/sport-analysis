"""
Data import models.

football-data.co.uk CSV verilerinin depolanması için
normalize edilmiş veritabanı modelleri.
"""
from django.db import models

from apps.core.models import TimeStampedModel


class Country(TimeStampedModel):
    """Ülke tanımları."""

    name = models.CharField(max_length=100, verbose_name="Ülke Adı")
    code = models.CharField(max_length=5, unique=True, verbose_name="Ülke Kodu")

    class Meta:
        verbose_name = "Ülke"
        verbose_name_plural = "Ülkeler"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class League(TimeStampedModel):
    """Lig tanımları.

    football-data.co.uk lig kodları (E0, T1, SP1 vb.) kullanılır.
    """

    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="leagues",
        verbose_name="Ülke",
    )
    name = models.CharField(max_length=200, verbose_name="Lig Adı")
    code = models.CharField(max_length=10, unique=True, verbose_name="Lig Kodu")
    tier = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Lig Seviyesi",
        help_text="1 = Birinci lig, 2 = İkinci lig, vb.",
    )
    is_active = models.BooleanField(default=True, verbose_name="Aktif")

    class Meta:
        verbose_name = "Lig"
        verbose_name_plural = "Ligler"
        ordering = ["country__name", "tier"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class Season(TimeStampedModel):
    """Sezon tanımları.

    Örnek: name="2024-25", code="2425", start_year=2024, end_year=2025
    """

    name = models.CharField(max_length=10, verbose_name="Sezon Adı")
    code = models.CharField(max_length=4, verbose_name="Sezon Kodu")
    start_year = models.PositiveSmallIntegerField(verbose_name="Başlangıç Yılı")
    end_year = models.PositiveSmallIntegerField(verbose_name="Bitiş Yılı")

    class Meta:
        verbose_name = "Sezon"
        verbose_name_plural = "Sezonlar"
        ordering = ["-start_year"]
        constraints = [
            models.UniqueConstraint(
                fields=["start_year", "end_year"],
                name="unique_season",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Team(TimeStampedModel):
    """Takım tanımları.

    Canonical (kurallı) takım adlarını tutar.
    CSV'lerdeki farklı yazılışlar TeamAlias üzerinden eşlenir.
    """

    name = models.CharField(max_length=200, unique=True, verbose_name="Takım Adı")
    country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="teams",
        verbose_name="Ülke",
    )

    class Meta:
        verbose_name = "Takım"
        verbose_name_plural = "Takımlar"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class TeamAlias(TimeStampedModel):
    """Takım isim varyasyonları.

    CSV dosyalarındaki farklı takım isim yazılışlarını
    canonical Team kaydına eşler.
    Örnek: "Man United", "Manchester United", "Man Utd" → Team("Manchester United")
    """

    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="aliases",
        verbose_name="Takım",
    )
    alias = models.CharField(
        max_length=200,
        unique=True,
        verbose_name="Takma Ad",
        help_text="CSV dosyasındaki takım adı yazılışı",
    )

    class Meta:
        verbose_name = "Takım Takma Adı"
        verbose_name_plural = "Takım Takma Adları"
        ordering = ["alias"]

    def __str__(self) -> str:
        return f"{self.alias} → {self.team.name}"


class Bookmaker(TimeStampedModel):
    """Bahis şirketi tanımları.

    football-data.co.uk'deki bahis şirketi kodları (B365, BW, PS vb.).
    """

    name = models.CharField(max_length=100, verbose_name="Bahis Şirketi Adı")
    code = models.CharField(max_length=10, unique=True, verbose_name="Kod")
    is_active = models.BooleanField(
        default=True,
        verbose_name="Aktif",
        help_text="Güncel sezonlarda hâlâ veri sağlıyor mu",
    )

    class Meta:
        verbose_name = "Bahis Şirketi"
        verbose_name_plural = "Bahis Şirketleri"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class Match(TimeStampedModel):
    """Maç kayıtları.

    Ana maç verileri: takımlar, tarih, skor, hakem.
    İstatistikler MatchStatistics'te, oranlar MatchOdds'da tutulur.
    """

    league = models.ForeignKey(
        League,
        on_delete=models.PROTECT,
        related_name="matches",
        verbose_name="Lig",
    )
    season = models.ForeignKey(
        Season,
        on_delete=models.PROTECT,
        related_name="matches",
        verbose_name="Sezon",
    )
    home_team = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name="home_matches",
        verbose_name="Ev Sahibi",
    )
    away_team = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name="away_matches",
        verbose_name="Deplasman",
    )
    date = models.DateField(db_index=True, verbose_name="Tarih")
    time = models.TimeField(null=True, blank=True, verbose_name="Saat")

    # Full time sonuçları
    full_time_home_goals = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="FT Ev Sahibi Gol"
    )
    full_time_away_goals = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="FT Deplasman Gol"
    )

    class MatchResult(models.TextChoices):
        HOME = "H", "Ev Sahibi"
        DRAW = "D", "Beraberlik"
        AWAY = "A", "Deplasman"

    full_time_result = models.CharField(
        max_length=1,
        choices=MatchResult.choices,
        blank=True,
        verbose_name="FT Sonuç",
    )

    # Half time sonuçları
    half_time_home_goals = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="HT Ev Sahibi Gol"
    )
    half_time_away_goals = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="HT Deplasman Gol"
    )
    half_time_result = models.CharField(
        max_length=1,
        choices=MatchResult.choices,
        blank=True,
        verbose_name="HT Sonuç",
    )

    referee = models.CharField(
        max_length=100, blank=True, verbose_name="Hakem"
    )

    class Meta:
        verbose_name = "Maç"
        verbose_name_plural = "Maçlar"
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(
                fields=["league", "season", "home_team", "away_team", "date"],
                name="unique_match",
            ),
            models.CheckConstraint(
                check=~models.Q(home_team=models.F("away_team")),
                name="different_teams",
            ),
        ]
        indexes = [
            models.Index(fields=["league", "season"]),
            models.Index(fields=["home_team", "away_team"]),
            models.Index(fields=["date", "league"]),
        ]

    def __str__(self) -> str:
        return (
            f"{self.home_team} vs {self.away_team} "
            f"({self.date:%Y-%m-%d}, {self.league.code})"
        )

    @property
    def score(self) -> str:
        """Maç skorunu döner. Örnek: '2-1'"""
        if self.full_time_home_goals is not None and self.full_time_away_goals is not None:
            return f"{self.full_time_home_goals}-{self.full_time_away_goals}"
        return "N/A"


class MatchStatistics(TimeStampedModel):
    """Maç istatistikleri.

    Şut, korner, faul, kart gibi detaylı maç istatistikleri.
    Her alanın null olabilmesi eski sezonlarda veri eksikliğine izin verir.
    """

    match = models.OneToOneField(
        Match,
        on_delete=models.CASCADE,
        related_name="statistics",
        verbose_name="Maç",
    )

    # Şut istatistikleri
    home_shots = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Ev Şut")
    away_shots = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Dep Şut")
    home_shots_on_target = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Ev İsabetli Şut"
    )
    away_shots_on_target = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Dep İsabetli Şut"
    )

    # Korner
    home_corners = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Ev Korner")
    away_corners = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Dep Korner")

    # Faul
    home_fouls = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Ev Faul")
    away_fouls = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Dep Faul")

    # Sarı kart
    home_yellow_cards = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Ev Sarı Kart"
    )
    away_yellow_cards = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Dep Sarı Kart"
    )

    # Kırmızı kart
    home_red_cards = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Ev Kırmızı Kart"
    )
    away_red_cards = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Dep Kırmızı Kart"
    )

    class Meta:
        verbose_name = "Maç İstatistiği"
        verbose_name_plural = "Maç İstatistikleri"

    def __str__(self) -> str:
        return f"İstatistik: {self.match}"


class MatchOdds(TimeStampedModel):
    """Maç bahis oranları (normalize).

    Her satır bir (maç, bahis şirketi, market tipi, kapanış/açılış) kombinasyonu.
    Normalize yapı: her bookmaker×market×timing ayrı satır.
    """

    class MarketType(models.TextChoices):
        MATCH_ODDS = "1X2", "1X2 (Maç Sonucu)"
        OVER_UNDER_25 = "OU25", "Üst/Alt 2.5"
        ASIAN_HANDICAP = "AH", "Asya Handikap"

    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name="odds",
        verbose_name="Maç",
    )
    bookmaker = models.ForeignKey(
        Bookmaker,
        on_delete=models.PROTECT,
        related_name="odds",
        verbose_name="Bahis Şirketi",
    )
    market_type = models.CharField(
        max_length=4,
        choices=MarketType.choices,
        verbose_name="Market Tipi",
    )
    is_closing = models.BooleanField(
        default=False,
        verbose_name="Kapanış Oranı",
        help_text="True = kapanış oranı, False = açılış oranı",
    )

    # 1X2 market oranları: outcome_1=Home, outcome_x=Draw, outcome_2=Away
    # OU25 market: outcome_1=Over 2.5, outcome_2=Under 2.5, outcome_x boş
    # AH market: outcome_1=Home AH, outcome_2=Away AH, outcome_x boş
    outcome_1 = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Oran 1"
    )
    outcome_x = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Oran X"
    )
    outcome_2 = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Oran 2"
    )

    # Asian Handicap değeri (sadece AH market için)
    handicap_value = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Handikap Değeri",
        help_text="Asya Handikap çizgisi (örn: -0.50, +1.25)",
    )

    class Meta:
        verbose_name = "Maç Oranı"
        verbose_name_plural = "Maç Oranları"
        constraints = [
            models.UniqueConstraint(
                fields=["match", "bookmaker", "market_type", "is_closing"],
                name="unique_match_odds",
            ),
        ]
        indexes = [
            models.Index(fields=["match", "market_type"]),
            models.Index(fields=["bookmaker", "market_type"]),
        ]

    def __str__(self) -> str:
        closing = "C" if self.is_closing else "O"
        return (
            f"{self.bookmaker.code} {self.market_type} [{closing}]: "
            f"{self.outcome_1}/{self.outcome_x}/{self.outcome_2}"
        )


class MarketAggregate(TimeStampedModel):
    """Market toplu istatistikleri.

    Her maç için market bazında max/avg değerler ve bahisçi sayısı.
    BetBrain (Bb) ve modern Max/Avg sütunlarının normalize karşılığı.
    """

    class MarketType(models.TextChoices):
        MATCH_ODDS = "1X2", "1X2 (Maç Sonucu)"
        OVER_UNDER_25 = "OU25", "Üst/Alt 2.5"
        ASIAN_HANDICAP = "AH", "Asya Handikap"

    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name="market_aggregates",
        verbose_name="Maç",
    )
    market_type = models.CharField(
        max_length=4,
        choices=MarketType.choices,
        verbose_name="Market Tipi",
    )
    is_closing = models.BooleanField(
        default=False,
        verbose_name="Kapanış",
    )

    # Max oranlar
    max_outcome_1 = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Max Oran 1"
    )
    max_outcome_x = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Max Oran X"
    )
    max_outcome_2 = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Max Oran 2"
    )

    # Avg oranlar
    avg_outcome_1 = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Avg Oran 1"
    )
    avg_outcome_x = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Avg Oran X"
    )
    avg_outcome_2 = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True, verbose_name="Avg Oran 2"
    )

    # Kaç bahisçiden hesaplandı
    num_bookmakers = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Bahisçi Sayısı"
    )

    # Asian Handicap çizgisi (AH market için)
    handicap_value = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Handikap Değeri",
    )

    class Meta:
        verbose_name = "Market Toplu İstatistik"
        verbose_name_plural = "Market Toplu İstatistikleri"
        constraints = [
            models.UniqueConstraint(
                fields=["match", "market_type", "is_closing"],
                name="unique_market_aggregate",
            ),
        ]
        indexes = [
            models.Index(fields=["match", "market_type"]),
        ]

    def __str__(self) -> str:
        closing = "C" if self.is_closing else "O"
        return f"Agg {self.market_type} [{closing}]: {self.match}"
