"""
football-data.co.uk'den futbol maç verilerini import eden management command.

Kullanım:
    # Tek bir lig ve sezon
    python manage.py import_football_data --leagues T1 --seasons 2425

    # Birden fazla lig
    python manage.py import_football_data --leagues E0,E1,T1 --seasons 2324,2425

    # Tüm ligler, tüm sezonlar
    python manage.py import_football_data --all

    # Dry run (veritabanına yazmadan simüle et)
    python manage.py import_football_data --all --dry-run

    # Mevcut maçları tekrar yaz (skip-existing'i devre dışı bırak)
    python manage.py import_football_data --leagues T1 --seasons 2425 --no-skip-existing

    # Detaylı çıktı
    python manage.py import_football_data --all --verbose
"""
import time

from django.core.management.base import BaseCommand, CommandError

from apps.data_import.constants import (
    FIRST_SEASON_START_YEAR,
    LATEST_SEASON_START_YEAR,
    LEAGUES,
    generate_season_code,
)
from apps.data_import.services import FootballDataService


class Command(BaseCommand):
    help = "football-data.co.uk'den futbol maç verilerini import eder."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--leagues",
            type=str,
            default="",
            help=(
                "Virgülle ayrılmış lig kodları (örn: E0,T1,SP1). "
                "Boş bırakılırsa --all ile birlikte tüm ligler."
            ),
        )
        parser.add_argument(
            "--seasons",
            type=str,
            default="",
            help=(
                "Virgülle ayrılmış sezon kodları (örn: 2324,2425). "
                "Boş bırakılırsa --all ile birlikte tüm sezonlar."
            ),
        )
        parser.add_argument(
            "--all",
            action="store_true",
            default=False,
            help="Tüm ligleri ve tüm sezonları import et.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            default=False,
            help="Veritabanına yazmadan simüle et.",
        )
        parser.add_argument(
            "--no-skip-existing",
            action="store_true",
            default=False,
            help="Mevcut maçları atlamadan tekrar yaz (dikkatli kullan).",
        )
        parser.add_argument(
            "--verbose",
            action="store_true",
            default=False,
            help="Detaylı çıktı göster.",
        )

    def handle(self, *args, **options) -> None:
        leagues_str = options["leagues"]
        seasons_str = options["seasons"]
        import_all = options["all"]
        dry_run = options["dry_run"]
        no_skip = options["no_skip_existing"]
        verbose = options["verbose"]

        # Parametreleri parse et
        league_codes = self._parse_leagues(leagues_str, import_all)
        season_start_years = self._parse_seasons(seasons_str, import_all)

        # Özet bilgi
        self.stdout.write(self.style.MIGRATE_HEADING("=== Football Data Import ==="))

        if dry_run:
            self.stdout.write(self.style.WARNING("[DRY RUN MODE]"))

        self.stdout.write(f"Ligler: {', '.join(league_codes) if league_codes else 'TÜMÜ'}")
        self.stdout.write(f"Sezonlar: {len(season_start_years) if season_start_years else 'TÜMÜ'} sezon")
        self.stdout.write(f"Mevcut maçları atla: {not no_skip}")
        self.stdout.write("")

        # Import başlat
        start_time = time.time()

        result = FootballDataService.import_all(
            league_codes=league_codes if league_codes else None,
            season_start_years=season_start_years if season_start_years else None,
            skip_existing=not no_skip,
            dry_run=dry_run,
        )

        elapsed = time.time() - start_time

        # Sonuçları yazdır
        self.stdout.write("")
        self.stdout.write(self.style.MIGRATE_HEADING("=== Import Sonuçları ==="))
        self.stdout.write(f"Süre: {elapsed:.1f} saniye")
        self.stdout.write(f"Başarılı import: {result['successful_imports']}")
        self.stdout.write(f"Atlanan import: {result['skipped_imports']}")
        self.stdout.write(f"Başarısız import: {result['failed_imports']}")
        self.stdout.write("")
        self.stdout.write(f"Toplam maç oluşturuldu: {result['total_matches_created']}")
        self.stdout.write(f"Toplam maç atlandı: {result['total_matches_skipped']}")
        self.stdout.write(f"Toplam istatistik: {result['total_stats_created']}")
        self.stdout.write(f"Toplam oran kaydı: {result['total_odds_created']}")
        self.stdout.write(f"Toplam aggregate: {result['total_aggregates_created']}")
        self.stdout.write(f"Toplam hata: {result['total_errors']}")

        if verbose and result.get("details"):
            self.stdout.write("")
            self.stdout.write(self.style.MIGRATE_HEADING("=== Detaylar ==="))
            for detail in result["details"]:
                if "error" in detail:
                    self.stdout.write(
                        self.style.ERROR(
                            f"  {detail['league']} {detail['season']}: HATA - {detail['error']}"
                        )
                    )
                elif detail.get("matches_created", 0) > 0:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"  {detail['league']} {detail['season']}: "
                            f"{detail['matches_created']} maç, "
                            f"{detail['odds_created']} oran, "
                            f"{detail.get('stats_created', 0)} istatistik"
                        )
                    )
                elif detail.get("matches_skipped", 0) > 0:
                    self.stdout.write(
                        f"  {detail['league']} {detail['season']}: "
                        f"{detail['matches_skipped']} maç atlandı (mevcut)"
                    )

        if result["total_matches_created"] > 0:
            self.stdout.write("")
            self.stdout.write(
                self.style.SUCCESS(
                    f"Import tamamlandı! {result['total_matches_created']} yeni maç kaydedildi."
                )
            )
        elif result["total_matches_skipped"] > 0:
            self.stdout.write("")
            self.stdout.write(
                self.style.WARNING(
                    "Tüm maçlar zaten mevcut. Tekrar yazmak için --no-skip-existing kullanın."
                )
            )

    def _parse_leagues(self, leagues_str: str, import_all: bool) -> list[str] | None:
        """Lig kodlarını parse et ve doğrula."""
        if import_all and not leagues_str:
            return None  # Tüm ligler

        if not leagues_str:
            raise CommandError(
                "Lig kodları belirtilmeli (--leagues E0,T1) veya --all kullanılmalı."
            )

        codes = [c.strip() for c in leagues_str.split(",") if c.strip()]
        invalid = [c for c in codes if c not in LEAGUES]
        if invalid:
            available = ", ".join(sorted(LEAGUES.keys()))
            raise CommandError(
                f"Geçersiz lig kodu: {', '.join(invalid)}. "
                f"Geçerli kodlar: {available}"
            )

        return codes

    def _parse_seasons(self, seasons_str: str, import_all: bool) -> list[int] | None:
        """Sezon kodlarını parse et ve start_year listesine çevir."""
        if import_all and not seasons_str:
            return None  # Tüm sezonlar

        if not seasons_str:
            raise CommandError(
                "Sezon kodları belirtilmeli (--seasons 2324,2425) veya --all kullanılmalı."
            )

        codes = [c.strip() for c in seasons_str.split(",") if c.strip()]
        start_years = []

        for code in codes:
            if len(code) != 4 or not code.isdigit():
                raise CommandError(
                    f"Geçersiz sezon kodu: {code}. Format: 4 haneli (örn: 2425, 0506, 9394)"
                )

            start_2digit = int(code[:2])
            start_year = start_2digit + (1900 if start_2digit >= 93 else 2000)

            if start_year < FIRST_SEASON_START_YEAR or start_year > LATEST_SEASON_START_YEAR:
                raise CommandError(
                    f"Sezon {code} aralık dışı. "
                    f"Geçerli aralık: {generate_season_code(start_year=FIRST_SEASON_START_YEAR)} - "
                    f"{generate_season_code(start_year=LATEST_SEASON_START_YEAR)}"
                )

            start_years.append(start_year)

        return start_years
