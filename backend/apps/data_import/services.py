"""
Football data import service.

football-data.co.uk'den CSV dosyalarını indirip parse eder ve
veritabanına kaydeder.

CSV yapısı dönemlere göre değişir:
- 1993-94: Sadece 7 sütun (Div, Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR)
- 2005-06: ~67 sütun (istatistikler + BetBrain aggregates + ~10 bahisçi)
- 2024-25: ~111 sütun (modern bahisçiler + kapanış oranları + AH + OU)
"""
import csv
import io
import logging
from datetime import date, time
from decimal import Decimal, InvalidOperation
from typing import Any

import requests
from django.db import transaction

from apps.data_import.constants import (
    BASE_URL,
    BETBRAIN_AGGREGATE_COLUMNS,
    BETFAIR_EXCHANGE_1X2,
    BOOKMAKERS,
    COUNTRIES,
    LEAGUES,
    MARKET_AGGREGATE_COLUMNS,
    MATCH_COLUMN_MAP,
    ODDS_1X2_PREFIXES,
    ODDS_AH_PREFIXES,
    ODDS_OU25_PREFIXES,
    STATS_COLUMN_MAP,
    generate_season_code,
    generate_season_name,
    get_all_season_codes,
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
    TeamAlias,
)

logger = logging.getLogger(__name__)


class FootballDataService:
    """football-data.co.uk'den veri import eden servis.

    Bu servis CSV dosyalarını indirir, parse eder ve veritabanına kaydeder.
    Her dönemin farklı sütun yapısını graceful şekilde handle eder.
    """

    REQUEST_TIMEOUT = 30  # saniye

    @staticmethod
    def setup_reference_data() -> None:
        """Referans verilerini (ülkeler, ligler, sezonlar, bahisçiler) oluşturur.

        İlk çalıştırmada veritabanına tüm sabit verileri yükler.
        Mevcut kayıtları atlar (get_or_create).
        """
        logger.info("Referans verileri oluşturuluyor...")

        # Ülkeler
        country_objects: dict[str, Country] = {}
        for code, name in COUNTRIES.items():
            country, created = Country.objects.get_or_create(
                code=code,
                defaults={"name": name},
            )
            country_objects[code] = country
            if created:
                logger.debug("Ülke oluşturuldu: %s", name)

        # Ligler
        for league_code, (name, country_code, tier) in LEAGUES.items():
            _, created = League.objects.get_or_create(
                code=league_code,
                defaults={
                    "name": name,
                    "country": country_objects[country_code],
                    "tier": tier,
                },
            )
            if created:
                logger.debug("Lig oluşturuldu: %s (%s)", name, league_code)

        # Sezonlar
        for start_year, code, name in get_all_season_codes():
            _, created = Season.objects.get_or_create(
                start_year=start_year,
                end_year=start_year + 1,
                defaults={"code": code, "name": name},
            )
            if created:
                logger.debug("Sezon oluşturuldu: %s", name)

        # Bahis şirketleri
        for bm_code, (bm_name, is_active) in BOOKMAKERS.items():
            _, created = Bookmaker.objects.get_or_create(
                code=bm_code,
                defaults={"name": bm_name, "is_active": is_active},
            )
            if created:
                logger.debug("Bahisçi oluşturuldu: %s (%s)", bm_name, bm_code)

        logger.info("Referans verileri oluşturuldu.")

    @staticmethod
    def download_csv(*, league_code: str, season_code: str) -> str | None:
        """CSV dosyasını football-data.co.uk'den indirir.

        Args:
            league_code: Lig kodu (E0, T1, SP1...).
            season_code: Sezon kodu (2425, 0506...).

        Returns:
            CSV metni veya None (indirilemezse).
        """
        url = BASE_URL.format(season_code=season_code, league_code=league_code)
        logger.debug("CSV indiriliyor: %s", url)

        try:
            response = requests.get(url, timeout=FootballDataService.REQUEST_TIMEOUT)

            if response.status_code == 404:
                logger.warning("CSV bulunamadı (404): %s", url)
                return None

            response.raise_for_status()

            # Encoding tespiti — genelde Windows-1252 veya UTF-8
            content = response.content
            try:
                text = content.decode("utf-8")
            except UnicodeDecodeError:
                text = content.decode("latin-1")

            # Boş dosya kontrolü
            if not text.strip():
                logger.warning("Boş CSV: %s", url)
                return None

            return text

        except requests.RequestException as e:
            logger.error("CSV indirme hatası (%s): %s", url, e)
            return None

    @staticmethod
    def _parse_date(date_str: str) -> date | None:
        """CSV tarih string'ini date objesine çevirir.

        football-data.co.uk iki tarih formatı kullanır:
        - dd/mm/yy (eski sezonlar)
        - dd/mm/yyyy (yeni sezonlar)
        """
        if not date_str or not date_str.strip():
            return None

        date_str = date_str.strip()

        # dd/mm/yyyy formatı
        if len(date_str) == 10:
            try:
                parts = date_str.split("/")
                return date(int(parts[2]), int(parts[1]), int(parts[0]))
            except (ValueError, IndexError):
                pass

        # dd/mm/yy formatı
        if len(date_str) == 8:
            try:
                parts = date_str.split("/")
                year = int(parts[2])
                # 93-99 → 1993-1999, 00-30 → 2000-2030
                if year >= 93:
                    year += 1900
                else:
                    year += 2000
                return date(year, int(parts[1]), int(parts[0]))
            except (ValueError, IndexError):
                pass

        logger.warning("Tarih parse edilemedi: '%s'", date_str)
        return None

    @staticmethod
    def _parse_time(time_str: str) -> time | None:
        """CSV saat string'ini time objesine çevirir."""
        if not time_str or not time_str.strip():
            return None

        time_str = time_str.strip()

        try:
            parts = time_str.split(":")
            return time(int(parts[0]), int(parts[1]))
        except (ValueError, IndexError):
            return None

    @staticmethod
    def _safe_int(value: Any) -> int | None:
        """Güvenli integer dönüşümü. Boş/geçersiz değerlerde None döner."""
        if value is None or str(value).strip() == "":
            return None
        try:
            return int(float(str(value).strip()))
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _safe_decimal(value: Any) -> Decimal | None:
        """Güvenli Decimal dönüşümü. Boş/geçersiz değerlerde None döner."""
        if value is None or str(value).strip() == "":
            return None
        try:
            return Decimal(str(value).strip())
        except (InvalidOperation, ValueError, TypeError):
            return None

    @staticmethod
    def _get_or_create_team(
        *,
        csv_name: str,
        country: Country | None = None,
    ) -> Team:
        """CSV'deki takım adına göre Team kaydını bulur veya oluşturur.

        Önce TeamAlias üzerinden arar.
        Bulamazsa yeni Team + TeamAlias oluşturur.

        Args:
            csv_name: CSV'deki takım adı.
            country: Takımın ülkesi (league üzerinden).

        Returns:
            Eşleşen veya yeni oluşturulan Team kaydı.
        """
        if not csv_name:
            raise ValueError("csv_name boş olamaz")
        csv_name = csv_name.strip()

        # Önce alias tablosunda ara
        try:
            alias = TeamAlias.objects.select_related("team").get(alias=csv_name)
            return alias.team
        except TeamAlias.DoesNotExist:
            pass

        # Direkt Team adıyla ara
        try:
            team = Team.objects.get(name=csv_name)
            # Alias kaydı oluştur (ileride aramayı hızlandırır)
            TeamAlias.objects.get_or_create(team=team, alias=csv_name)
            return team
        except Team.DoesNotExist:
            pass

        # Yeni takım ve alias oluştur
        team = Team.objects.create(name=csv_name, country=country)
        TeamAlias.objects.create(team=team, alias=csv_name)
        logger.debug("Yeni takım oluşturuldu: %s", csv_name)
        return team

    @staticmethod
    def _parse_match_row(
        *,
        row: dict[str, str],
        columns: list[str],
    ) -> dict[str, Any]:
        """Tek bir CSV satırını parse eder.

        Args:
            row: CSV satırı (dict).
            columns: CSV sütun adları.

        Returns:
            Parse edilmiş veri dict'i.
        """

        def get(col: str) -> str:
            val = row.get(col)
            if val is None:
                return ""
            return str(val).strip()

        result: dict[str, Any] = {}

        # --- Temel maç bilgileri ---
        result["division"] = get("Div")
        result["date"] = FootballDataService._parse_date(get("Date"))
        result["time"] = FootballDataService._parse_time(get("Time"))
        result["home_team_name"] = get("HomeTeam") or get("HT")
        result["away_team_name"] = get("AwayTeam") or get("AT")

        result["full_time_home_goals"] = FootballDataService._safe_int(
            get("FTHG") or get("HG")
        )
        result["full_time_away_goals"] = FootballDataService._safe_int(
            get("FTAG") or get("AG")
        )
        result["full_time_result"] = get("FTR") or get("Res")

        result["half_time_home_goals"] = FootballDataService._safe_int(get("HTHG"))
        result["half_time_away_goals"] = FootballDataService._safe_int(get("HTAG"))
        result["half_time_result"] = get("HTR")

        result["referee"] = get("Referee")

        # --- İstatistikler ---
        stats: dict[str, int | None] = {}
        has_stats = False
        for csv_col, model_field in STATS_COLUMN_MAP.items():
            val = FootballDataService._safe_int(get(csv_col))
            stats[model_field] = val
            if val is not None:
                has_stats = True
        result["statistics"] = stats if has_stats else None

        # --- 1X2 Bahis oranları ---
        odds_list: list[dict[str, Any]] = []

        # Normal 1X2 oranları
        for prefix, bm_code in ODDS_1X2_PREFIXES.items():
            # Açılış oranları
            h = FootballDataService._safe_decimal(get(f"{prefix}H"))
            d = FootballDataService._safe_decimal(get(f"{prefix}D"))
            a = FootballDataService._safe_decimal(get(f"{prefix}A"))

            if h is not None or d is not None or a is not None:
                odds_list.append({
                    "bookmaker_code": bm_code,
                    "market_type": "1X2",
                    "is_closing": False,
                    "outcome_1": h,
                    "outcome_x": d,
                    "outcome_2": a,
                })

            # Kapanış oranları
            ch = FootballDataService._safe_decimal(get(f"{prefix}CH"))
            cd = FootballDataService._safe_decimal(get(f"{prefix}CD"))
            ca = FootballDataService._safe_decimal(get(f"{prefix}CA"))

            if ch is not None or cd is not None or ca is not None:
                odds_list.append({
                    "bookmaker_code": bm_code,
                    "market_type": "1X2",
                    "is_closing": True,
                    "outcome_1": ch,
                    "outcome_x": cd,
                    "outcome_2": ca,
                })

        # Betfair Exchange
        bfe_h = FootballDataService._safe_decimal(get(BETFAIR_EXCHANGE_1X2["home"]))
        bfe_d = FootballDataService._safe_decimal(get(BETFAIR_EXCHANGE_1X2["draw"]))
        bfe_a = FootballDataService._safe_decimal(get(BETFAIR_EXCHANGE_1X2["away"]))
        if bfe_h is not None or bfe_d is not None or bfe_a is not None:
            odds_list.append({
                "bookmaker_code": "BFE",
                "market_type": "1X2",
                "is_closing": False,
                "outcome_1": bfe_h,
                "outcome_x": bfe_d,
                "outcome_2": bfe_a,
            })

        # Over/Under 2.5 oranları
        for prefix, bm_code in ODDS_OU25_PREFIXES.items():
            over = FootballDataService._safe_decimal(get(f"{prefix}>2.5"))
            under = FootballDataService._safe_decimal(get(f"{prefix}<2.5"))

            if over is not None or under is not None:
                odds_list.append({
                    "bookmaker_code": bm_code,
                    "market_type": "OU25",
                    "is_closing": False,
                    "outcome_1": over,
                    "outcome_2": under,
                })

            # Kapanış
            c_over = FootballDataService._safe_decimal(get(f"{prefix}C>2.5"))
            c_under = FootballDataService._safe_decimal(get(f"{prefix}C<2.5"))

            if c_over is not None or c_under is not None:
                odds_list.append({
                    "bookmaker_code": bm_code,
                    "market_type": "OU25",
                    "is_closing": True,
                    "outcome_1": c_over,
                    "outcome_2": c_under,
                })

        # Asian Handicap oranları
        ah_handicap = FootballDataService._safe_decimal(get("AHh"))
        for prefix, bm_code in ODDS_AH_PREFIXES.items():
            ahh = FootballDataService._safe_decimal(get(f"{prefix}AHH"))
            aha = FootballDataService._safe_decimal(get(f"{prefix}AHA"))

            if ahh is not None or aha is not None:
                odds_list.append({
                    "bookmaker_code": bm_code,
                    "market_type": "AH",
                    "is_closing": False,
                    "outcome_1": ahh,
                    "outcome_2": aha,
                    "handicap_value": ah_handicap,
                })

            # Kapanış
            cahh = FootballDataService._safe_decimal(get(f"{prefix}CAHH"))
            caha = FootballDataService._safe_decimal(get(f"{prefix}CAHA"))

            if cahh is not None or caha is not None:
                odds_list.append({
                    "bookmaker_code": bm_code,
                    "market_type": "AH",
                    "is_closing": True,
                    "outcome_1": cahh,
                    "outcome_2": caha,
                    "handicap_value": ah_handicap,
                })

        result["odds"] = odds_list

        # --- Market Aggregates ---
        aggregates: list[dict[str, Any]] = []

        # Modern format (Max/Avg sütunları)
        for market, cols in MARKET_AGGREGATE_COLUMNS.items():
            # Açılış
            agg: dict[str, Any] = {"market_type": market, "is_closing": False}
            has_data = False

            if market == "1X2":
                agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_h"]))
                agg["max_outcome_x"] = FootballDataService._safe_decimal(get(cols["max_d"]))
                agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_a"]))
                agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_h"]))
                agg["avg_outcome_x"] = FootballDataService._safe_decimal(get(cols["avg_d"]))
                agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_a"]))
            elif market == "OU25":
                agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_over"]))
                agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_under"]))
                agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_over"]))
                agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_under"]))
            elif market == "AH":
                agg["handicap_value"] = FootballDataService._safe_decimal(get(cols["handicap"]))
                agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_h"]))
                agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_a"]))
                agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_h"]))
                agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_a"]))

            for k, v in agg.items():
                if k not in ("market_type", "is_closing") and v is not None:
                    has_data = True
                    break

            if has_data:
                aggregates.append(agg)

            # Kapanış aggregates
            closing_agg: dict[str, Any] = {"market_type": market, "is_closing": True}
            has_closing = False

            if market == "1X2":
                closing_agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_ch"]))
                closing_agg["max_outcome_x"] = FootballDataService._safe_decimal(get(cols["max_cd"]))
                closing_agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_ca"]))
                closing_agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_ch"]))
                closing_agg["avg_outcome_x"] = FootballDataService._safe_decimal(get(cols["avg_cd"]))
                closing_agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_ca"]))
            elif market == "OU25":
                closing_agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_c_over"]))
                closing_agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_c_under"]))
                closing_agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_c_over"]))
                closing_agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_c_under"]))
            elif market == "AH":
                closing_agg["handicap_value"] = FootballDataService._safe_decimal(get(cols["handicap"]))
                closing_agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_ch"]))
                closing_agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_ca"]))
                closing_agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_ch"]))
                closing_agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_ca"]))

            for k, v in closing_agg.items():
                if k not in ("market_type", "is_closing") and v is not None:
                    has_closing = True
                    break

            if has_closing:
                aggregates.append(closing_agg)

        # BetBrain eski format (Bb prefix'li sütunlar)
        for market, cols in BETBRAIN_AGGREGATE_COLUMNS.items():
            agg = {"market_type": market, "is_closing": False}
            has_data = False

            if "num_bookmakers" in cols:
                agg["num_bookmakers"] = FootballDataService._safe_int(get(cols["num_bookmakers"]))

            if market == "1X2":
                agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_h"]))
                agg["max_outcome_x"] = FootballDataService._safe_decimal(get(cols["max_d"]))
                agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_a"]))
                agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_h"]))
                agg["avg_outcome_x"] = FootballDataService._safe_decimal(get(cols["avg_d"]))
                agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_a"]))
            elif market == "OU25":
                agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_over"]))
                agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_under"]))
                agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_over"]))
                agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_under"]))
            elif market == "AH":
                agg["handicap_value"] = FootballDataService._safe_decimal(get(cols.get("handicap", "")))
                agg["max_outcome_1"] = FootballDataService._safe_decimal(get(cols["max_h"]))
                agg["max_outcome_2"] = FootballDataService._safe_decimal(get(cols["max_a"]))
                agg["avg_outcome_1"] = FootballDataService._safe_decimal(get(cols["avg_h"]))
                agg["avg_outcome_2"] = FootballDataService._safe_decimal(get(cols["avg_a"]))

            for k, v in agg.items():
                if k not in ("market_type", "is_closing") and v is not None:
                    has_data = True
                    break

            # BetBrain verisi varsa ve modern aggregate yoksa ekle
            if has_data:
                # Aynı market için modern aggregate zaten eklenmişse atla
                existing = [a for a in aggregates if a["market_type"] == market and not a["is_closing"]]
                if not existing:
                    aggregates.append(agg)

        result["aggregates"] = aggregates

        return result

    @staticmethod
    @transaction.atomic
    def import_season(
        *,
        league_code: str,
        season_code: str,
        skip_existing: bool = True,
        dry_run: bool = False,
    ) -> dict[str, int]:
        """Bir lig ve sezonu import eder.

        Args:
            league_code: Lig kodu.
            season_code: Sezon kodu.
            skip_existing: Mevcut maçları atla.
            dry_run: Veritabanına yazmadan simüle et.

        Returns:
            İstatistikler dict'i: matches_created, matches_skipped, errors, odds_created, stats_created
        """
        stats = {
            "matches_created": 0,
            "matches_skipped": 0,
            "errors": 0,
            "odds_created": 0,
            "stats_created": 0,
            "aggregates_created": 0,
        }

        # Referans verileri al
        try:
            league = League.objects.select_related("country").get(code=league_code)
        except League.DoesNotExist:
            logger.error("Lig bulunamadı: %s", league_code)
            return stats

        # Sezon kodu → start_year hesapla
        start_year_2digit = int(season_code[:2])
        start_year = start_year_2digit + (1900 if start_year_2digit >= 93 else 2000)

        try:
            season = Season.objects.get(start_year=start_year, end_year=start_year + 1)
        except Season.DoesNotExist:
            logger.error("Sezon bulunamadı: %s (start_year=%d)", season_code, start_year)
            return stats

        # CSV indir
        csv_text = FootballDataService.download_csv(
            league_code=league_code,
            season_code=season_code,
        )
        if csv_text is None:
            return stats

        # CSV parse et
        reader = csv.DictReader(io.StringIO(csv_text))
        columns = reader.fieldnames or []
        logger.info(
            "CSV parse ediliyor: %s %s (%d sütun)",
            league_code, season_code, len(columns),
        )

        # Bookmaker cache oluştur
        bookmaker_cache: dict[str, Bookmaker] = {}
        for bm in Bookmaker.objects.all():
            bookmaker_cache[bm.code] = bm

        rows_to_process = []
        for row in reader:
            # Boş satırları atla (CSV sonundaki trailing commas)
            home = (row.get("HomeTeam") or row.get("HT") or "").strip()
            away = (row.get("AwayTeam") or row.get("AT") or "").strip()
            if not home or not away:
                continue
            rows_to_process.append(row)

        logger.info(
            "%s %s: %d maç satırı bulundu",
            league_code, season_code, len(rows_to_process),
        )

        if dry_run:
            stats["matches_created"] = len(rows_to_process)
            logger.info("[DRY RUN] %d maç import edilecekti", len(rows_to_process))
            return stats

        # Satırları işle
        for row in rows_to_process:
            try:
                parsed = FootballDataService._parse_match_row(
                    row=row, columns=columns,
                )

                if parsed["date"] is None:
                    logger.warning(
                        "Tarih eksik, satır atlanıyor: %s vs %s",
                        parsed["home_team_name"], parsed["away_team_name"],
                    )
                    stats["errors"] += 1
                    continue

                # Takımları bul/oluştur
                home_team = FootballDataService._get_or_create_team(
                    csv_name=parsed["home_team_name"],
                    country=league.country,
                )
                away_team = FootballDataService._get_or_create_team(
                    csv_name=parsed["away_team_name"],
                    country=league.country,
                )

                # Mevcut maç kontrolü
                if skip_existing:
                    exists = Match.objects.filter(
                        league=league,
                        season=season,
                        home_team=home_team,
                        away_team=away_team,
                        date=parsed["date"],
                    ).exists()
                    if exists:
                        stats["matches_skipped"] += 1
                        continue

                # Maç oluştur
                match = Match.objects.create(
                    league=league,
                    season=season,
                    home_team=home_team,
                    away_team=away_team,
                    date=parsed["date"],
                    time=parsed["time"],
                    full_time_home_goals=parsed["full_time_home_goals"],
                    full_time_away_goals=parsed["full_time_away_goals"],
                    full_time_result=parsed["full_time_result"],
                    half_time_home_goals=parsed["half_time_home_goals"],
                    half_time_away_goals=parsed["half_time_away_goals"],
                    half_time_result=parsed["half_time_result"],
                    referee=parsed["referee"],
                )
                stats["matches_created"] += 1

                # İstatistikler
                if parsed["statistics"]:
                    MatchStatistics.objects.create(
                        match=match,
                        **parsed["statistics"],
                    )
                    stats["stats_created"] += 1

                # Bahis oranları
                odds_objects = []
                for odds_data in parsed["odds"]:
                    bm_code = odds_data.pop("bookmaker_code")
                    bookmaker = bookmaker_cache.get(bm_code)
                    if bookmaker is None:
                        # Bilinmeyen bahisçiyi oluştur
                        bookmaker, _ = Bookmaker.objects.get_or_create(
                            code=bm_code,
                            defaults={"name": bm_code, "is_active": False},
                        )
                        bookmaker_cache[bm_code] = bookmaker

                    odds_objects.append(MatchOdds(
                        match=match,
                        bookmaker=bookmaker,
                        **odds_data,
                    ))

                if odds_objects:
                    MatchOdds.objects.bulk_create(odds_objects)
                    stats["odds_created"] += len(odds_objects)

                # Market aggregates
                agg_objects = []
                for agg_data in parsed["aggregates"]:
                    agg_objects.append(MarketAggregate(
                        match=match,
                        **agg_data,
                    ))

                if agg_objects:
                    MarketAggregate.objects.bulk_create(agg_objects)
                    stats["aggregates_created"] += len(agg_objects)

            except Exception as e:
                logger.error(
                    "Satır işleme hatası (%s %s): %s",
                    league_code, season_code, e,
                )
                stats["errors"] += 1
                continue

        return stats

    @staticmethod
    def import_all(
        *,
        league_codes: list[str] | None = None,
        season_start_years: list[int] | None = None,
        skip_existing: bool = True,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Birden fazla lig ve sezonu toplu import eder.

        Args:
            league_codes: Import edilecek lig kodları. None = tüm ligler.
            season_start_years: Import edilecek sezon başlangıç yılları. None = tüm sezonlar.
            skip_existing: Mevcut maçları atla.
            dry_run: Veritabanına yazmadan simüle et.

        Returns:
            Toplu istatistikler dict'i.
        """
        # Referans verilerini oluştur
        FootballDataService.setup_reference_data()

        # Lig listesi
        if league_codes:
            leagues = list(League.objects.filter(code__in=league_codes))
        else:
            leagues = list(League.objects.filter(is_active=True))

        # Sezon listesi
        if season_start_years:
            seasons = list(Season.objects.filter(start_year__in=season_start_years))
        else:
            seasons = list(Season.objects.all())

        total_stats = {
            "total_matches_created": 0,
            "total_matches_skipped": 0,
            "total_errors": 0,
            "total_odds_created": 0,
            "total_stats_created": 0,
            "total_aggregates_created": 0,
            "successful_imports": 0,
            "failed_imports": 0,
            "skipped_imports": 0,
            "details": [],
        }

        total_combinations = len(leagues) * len(seasons)
        current = 0

        for league in leagues:
            for season in seasons:
                current += 1
                season_code = season.code
                logger.info(
                    "[%d/%d] Import: %s %s (%s)...",
                    current, total_combinations,
                    league.code, season.name, season_code,
                )

                try:
                    result = FootballDataService.import_season(
                        league_code=league.code,
                        season_code=season_code,
                        skip_existing=skip_existing,
                        dry_run=dry_run,
                    )

                    detail = {
                        "league": league.code,
                        "season": season.name,
                        **result,
                    }
                    total_stats["details"].append(detail)

                    if result["matches_created"] > 0 or result["matches_skipped"] > 0:
                        total_stats["successful_imports"] += 1
                    else:
                        total_stats["skipped_imports"] += 1

                    total_stats["total_matches_created"] += result["matches_created"]
                    total_stats["total_matches_skipped"] += result["matches_skipped"]
                    total_stats["total_errors"] += result["errors"]
                    total_stats["total_odds_created"] += result["odds_created"]
                    total_stats["total_stats_created"] += result["stats_created"]
                    total_stats["total_aggregates_created"] += result["aggregates_created"]

                    logger.info(
                        "  → %d maç oluşturuldu, %d atlandı, %d hata",
                        result["matches_created"],
                        result["matches_skipped"],
                        result["errors"],
                    )

                except Exception as e:
                    logger.error(
                        "Import hatası (%s %s): %s",
                        league.code, season.name, e,
                    )
                    total_stats["failed_imports"] += 1
                    total_stats["details"].append({
                        "league": league.code,
                        "season": season.name,
                        "error": str(e),
                    })

        return total_stats
