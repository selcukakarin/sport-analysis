# Backend State

> Bu dosya projenin backend tarafının güncel durumunu yansıtır.
> Her backend değişikliğinde (yeni model, endpoint, servis vb.) bu dosya güncellenmelidir.
> Son güncelleme: 2026-03-23

## Django Apps

### core (`apps.core`)
- **Amaç**: Ortak abstract modeller ve DRF core utility'leri
- **Modeller**: TimeStampedModel (abstract), SoftDeleteModel (abstract)
- **Utility'ler**: pagination.py, exceptions.py, renderers.py
- **Durumu**: Aktif

### data_import (`apps.data_import`)
- **Amaç**: football-data.co.uk'den CSV veri toplama pipeline'ı
- **Modeller**: Country, League, Season, Team, TeamAlias, Bookmaker, Match, MatchStatistics, MatchOdds, MarketAggregate
- **Durumu**: Aktif — tüm veri importu tamamlandı (235K+ maç)

---

## Modeller

### core.TimeStampedModel (abstract)
- **Alanlar**: created_at, updated_at (auto)
- **Kullanım**: Tüm concrete modellerin base class'ı

### core.SoftDeleteModel (abstract)
- **Üst sınıf**: TimeStampedModel
- **Alanlar**: is_deleted, deleted_at
- **Kullanım**: Soft delete gereken modeller için

### data_import.Country
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: code (unique, 2 char), name
- **Kayıt**: 11 ülke

### data_import.League
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: code (unique), name, tier, is_active
- **İlişkiler**: → Country (FK)
- **Kayıt**: 22 lig

### data_import.Season
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: code, name, start_year, end_year
- **Constraint**: UNIQUE(start_year, end_year)
- **Kayıt**: 32 sezon (1993-2025)

### data_import.Team
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: name (unique)
- **İlişkiler**: → Country (FK, nullable)
- **Kayıt**: 808 takım

### data_import.TeamAlias
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: alias (unique)
- **İlişkiler**: → Team (FK)
- **Kayıt**: 808 alias

### data_import.Bookmaker
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: code (unique), name, is_active
- **Kayıt**: 21 bahisçi

### data_import.Match
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: date, time, full_time_home/away_goals, full_time_result, half_time_*, referee
- **İlişkiler**: → League (FK), → Season (FK), → Team (FK, home_team), → Team (FK, away_team)
- **Constraint**: UNIQUE(league, season, home_team, away_team, date)
- **Kayıt**: 235,490

### data_import.MatchStatistics
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: home/away shots, shots_on_target, fouls, corners, yellow/red cards
- **İlişkiler**: → Match (OneToOne)
- **Kayıt**: 126,658

### data_import.MatchOdds
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: market_type (1X2/OU25/AH), is_closing, outcome_1/x/2, handicap_value
- **İlişkiler**: → Match (FK), → Bookmaker (FK)
- **Constraint**: UNIQUE(match, bookmaker, market_type, is_closing)
- **Kayıt**: 2,077,809

### data_import.MarketAggregate
- **Üst sınıf**: TimeStampedModel
- **Anahtar alanlar**: market_type, is_closing, max/avg outcome_1/x/2, handicap_value, num_bookmakers
- **İlişkiler**: → Match (FK)
- **Constraint**: UNIQUE(match, market_type, is_closing)
- **Kayıt**: 599,728

---

## API Endpoints

### Countries (`/api/v1/countries/`)
- `GET /api/v1/countries/` → Tüm ülkeleri listele
- `GET /api/v1/countries/{id}/` → Ülke detayı
- **ViewSet**: CountryViewSet (read-only)
- **Serializer**: CountrySerializer

### Leagues (`/api/v1/leagues/`)
- `GET /api/v1/leagues/` → Lig listesi (?country_id, ?is_active)
- `GET /api/v1/leagues/{id}/` → Lig detayı (nested country)
- **ViewSet**: LeagueViewSet (read-only)
- **Serializer**: LeagueListSerializer / LeagueDetailSerializer

### Seasons (`/api/v1/seasons/`)
- `GET /api/v1/seasons/` → Sezon listesi
- `GET /api/v1/seasons/{id}/` → Sezon detayı
- **ViewSet**: SeasonViewSet (read-only)
- **Serializer**: SeasonSerializer

### Teams (`/api/v1/teams/`)
- `GET /api/v1/teams/` → Takım listesi (?country_id, ?search) — paginated
- `GET /api/v1/teams/{id}/` → Takım detayı (nested country, aliases)
- **ViewSet**: TeamViewSet (read-only)
- **Serializer**: TeamListSerializer / TeamDetailSerializer

### Bookmakers (`/api/v1/bookmakers/`)
- `GET /api/v1/bookmakers/` → Bahis şirketi listesi (?is_active)
- `GET /api/v1/bookmakers/{id}/` → Bahis şirketi detayı
- **ViewSet**: BookmakerViewSet (read-only)
- **Serializer**: BookmakerSerializer

### Matches (`/api/v1/matches/`)
- `GET /api/v1/matches/` → Maç listesi (?league_id, ?season_id, ?team_id, ?date_from, ?date_to) — paginated
- `GET /api/v1/matches/{id}/` → Maç detayı (nested statistics, odds, market_aggregates)
- **ViewSet**: MatchViewSet (read-only)
- **Serializer**: MatchListSerializer / MatchDetailSerializer

### Docs
- `GET /api/schema/` → OpenAPI JSON schema (drf-spectacular)
- `GET /api/docs/` → Swagger UI
- `GET /api/redoc/` → ReDoc

---

## Servisler (Business Logic)

### FootballDataService (`apps/data_import/services.py`)
- `setup_reference_data()` → Ülke, lig, sezon, bahisçi referans verilerini oluşturur
- `download_csv(*, league_code, season_code)` → CSV dosyasını indirir
- `import_season(*, league_code, season_code, skip_existing, dry_run)` → Bir lig-sezon çifti import eder
- `import_all(*, league_codes?, season_start_years?, skip_existing, dry_run)` → Toplu import
- `_parse_match_row(*, row, columns)` → Tek CSV satırını parse eder
- `_get_or_create_team(*, csv_name, country?)` → Takım bul/oluştur (alias desteğiyle)
- `_parse_date(date_str)`, `_parse_time(time_str)`, `_safe_int(value)`, `_safe_decimal(value)` → Yardımcı parse metodları

---

## Management Commands

### import_football_data (`apps/data_import/management/commands/import_football_data.py`)
- **Kullanım**: `python manage.py import_football_data --all --verbose`
- **Argümanlar**: `--leagues`, `--seasons`, `--all`, `--dry-run`, `--no-skip-existing`, `--verbose`
- **Durum**: Çalışıyor, tüm veri başarıyla import edildi

---

## Selector'lar (Query Layer)

### CountrySelector (`apps/data_import/selectors.py`)
- `get_list()` → Tüm ülkeler
- `get_by_id(*, country_id)` → Tek ülke

### LeagueSelector (`apps/data_import/selectors.py`)
- `get_list(*, country_id?, is_active?)` → Lig listesi (select_related country)
- `get_by_id(*, league_id)` → Tek lig

### SeasonSelector (`apps/data_import/selectors.py`)
- `get_list()` → Tüm sezonlar
- `get_by_id(*, season_id)` → Tek sezon

### TeamSelector (`apps/data_import/selectors.py`)
- `get_list(*, country_id?, search?)` → Takım listesi (icontains + alias arama)
- `get_by_id(*, team_id)` → Tek takım (prefetch aliases)

### BookmakerSelector (`apps/data_import/selectors.py`)
- `get_list(*, is_active?)` → Bahis şirketi listesi
- `get_by_id(*, bookmaker_id)` → Tek bahis şirketi

### MatchSelector (`apps/data_import/selectors.py`)
- `get_list(*, league_id?, season_id?, team_id?, date_from?, date_to?)` → Maç listesi (select_related)
- `get_by_id(*, match_id)` → Tek maç (select_related + prefetch odds, aggregates, statistics)

---

## Celery Tasks

```
Henüz task oluşturulmadı.
```

---

## Üçüncü Parti Entegrasyonlar

### football-data.co.uk
- **Amaç**: Tarihsel maç verileri, istatistikler, bahis oranları
- **Format**: CSV
- **URL pattern**: `https://www.football-data.co.uk/mmz4281/{season_code}/{league_code}.csv`
- **Auth**: Yok (public)
- **Client**: `apps/data_import/services.py` (FootballDataService)

---

## Veritabanı Notları

- **Migration durumu**: `data_import.0001_initial` uygulandı
- **Toplam kayıt**: ~3M+ (235K maç + 2M+ odds + 600K aggregate + 127K stats)
- **Özel constraint'ler**: Match UNIQUE(league, season, home_team, away_team, date), MatchOdds UNIQUE(match, bookmaker, market_type, is_closing), MarketAggregate UNIQUE(match, market_type, is_closing)

---

## Ortam Değişkenleri (Backend)

| Değişken | Açıklama | Zorunlu |
|----------|----------|---------|
| DJANGO_SECRET_KEY | Django secret key | Evet |
| DJANGO_DEBUG | Debug modu | Hayır (default: True in dev) |
| DJANGO_SETTINGS_MODULE | Settings modülü | Evet |
| DB_NAME | PostgreSQL veritabanı adı | Evet |
| DB_USER | PostgreSQL kullanıcı | Evet |
| DB_PASSWORD | PostgreSQL şifre | Evet |
| DB_HOST | PostgreSQL host | Evet |
| DB_PORT | PostgreSQL port | Evet |
