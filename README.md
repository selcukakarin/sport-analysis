# Sport Analysis

Futbol maç verilerini [football-data.co.uk](https://www.football-data.co.uk/)'den içe aktaran, REST API üzerinden sunan ve modern bir React arayüzüyle görselleştiren full-stack analiz platformu.

> **Stack:** Django 5.1 · Django REST Framework · PostgreSQL 16 · React 19 · TypeScript · Vite · Tailwind CSS

---

## İçindekiler

- [Özellikler](#özellikler)
- [Mimari](#mimari)
- [Teknolojiler](#teknolojiler)
- [Hızlı Başlangıç](#hızlı-başlangıç)
  - [Önkoşullar](#önkoşullar)
  - [1. Veritabanı (Docker)](#1-veritabanı-docker)
  - [2. Backend (Django)](#2-backend-django)
  - [3. Veri İçe Aktarma](#3-veri-i̇çe-aktarma)
  - [4. Frontend (React)](#4-frontend-react)
- [API](#api)
- [Proje Yapısı](#proje-yapısı)
- [Ortam Değişkenleri](#ortam-değişkenleri)
- [Katkıda Bulunma](#katkıda-bulunma)

---

## Özellikler

- ⚽ **Veri içe aktarma** — football-data.co.uk CSV verilerini lig ve sezon bazında tek komutla içe aktarır (`import_football_data`).
- 🔌 **REST API** — Ülke, lig, sezon, takım, bahis şirketi ve maç verileri için 6 salt-okunur endpoint.
- 📑 **Otomatik API dokümantasyonu** — `drf-spectacular` ile Swagger UI ve ReDoc.
- 🔎 **Filtreleme** — `django-filter` ile sorgu parametreli filtreleme.
- 🎨 **Modern frontend** — React 19 + Vite + Tailwind, veri çekimi için TanStack Query, grafikler için Recharts.
- 🐳 **Docker** — PostgreSQL için hazır `docker-compose` yapılandırması.
- 📮 **Postman koleksiyonu** — `Sport_Analysis_API_v1.postman_collection.json` ile hazır istek koleksiyonu.

---

## Mimari

```
football-data.co.uk (CSV)
          │
          ▼
  ┌───────────────┐      ┌──────────────┐      ┌──────────────┐
  │ import komutu │ ───▶ │  PostgreSQL  │ ◀──▶ │  Django API  │
  └───────────────┘      └──────────────┘      └──────┬───────┘
                                                      │ REST (/api/v1)
                                                      ▼
                                              ┌──────────────┐
                                              │ React (Vite) │
                                              └──────────────┘
```

---

## Teknolojiler

| Katman      | Teknolojiler                                                                             |
| ----------- | ---------------------------------------------------------------------------------------- |
| **Backend** | Django 5.1, Django REST Framework, drf-spectacular, django-filter, django-cors-headers   |
| **Veritabanı** | PostgreSQL 16                                                                          |
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS 4, TanStack Query, Zustand, React Router 7, Recharts, Axios, React Hook Form, Zod |
| **Araçlar** | Docker Compose, Postman, ESLint, Prettier                                                |

---

## Hızlı Başlangıç

### Önkoşullar

- [Docker](https://www.docker.com/) & Docker Compose
- Python 3.12+
- Node.js 20+

### 1. Veritabanı (Docker)

```bash
cp .env.example .env          # değerleri düzenle
docker compose up -d          # PostgreSQL 16'yı başlatır
```

### 2. Backend (Django)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements/base.txt

python manage.py migrate
python manage.py createsuperuser     # opsiyonel, /admin için
python manage.py runserver           # http://127.0.0.1:8000
```

### 3. Veri İçe Aktarma

football-data.co.uk'den maç verilerini içe aktarın:

```bash
# Belirli lig ve sezonlar (ör. İngiltere Premier Lig + Türkiye Süper Lig, 23/24 ve 24/25)
python manage.py import_football_data --leagues E0,T1 --seasons 2324,2425

# Tüm lig ve sezonlar
python manage.py import_football_data --all

# Veritabanına yazmadan simülasyon
python manage.py import_football_data --leagues E0 --seasons 2425 --dry-run
```

| Argüman              | Açıklama                                                       |
| -------------------- | ------------------------------------------------------------- |
| `--leagues`          | Virgülle ayrılmış lig kodları (ör. `E0,T1,SP1`).              |
| `--seasons`          | Virgülle ayrılmış sezon kodları (ör. `2324,2425`).           |
| `--all`              | Tüm ligleri ve sezonları içe aktarır.                         |
| `--dry-run`          | Veritabanına yazmadan simüle eder.                            |
| `--no-skip-existing` | Mevcut maçları atlamadan yeniden yazar (dikkatli kullanın).   |
| `--verbose`          | Detaylı çıktı gösterir.                                       |

### 4. Frontend (React)

```bash
cd frontend
cp .env.example .env          # VITE_API_BASE_URL'i kontrol et
npm install
npm run dev                   # http://127.0.0.1:5173
```

---

## API

Tüm endpoint'ler `/api/v1/` altında sunulur ve salt-okunurdur (`GET`).

| Endpoint               | Açıklama                  |
| ---------------------- | ------------------------- |
| `/api/v1/countries/`   | Ülkeler                   |
| `/api/v1/leagues/`     | Ligler                    |
| `/api/v1/seasons/`     | Sezonlar                  |
| `/api/v1/teams/`       | Takımlar                  |
| `/api/v1/bookmakers/`  | Bahis şirketleri          |
| `/api/v1/matches/`     | Maçlar (skor, oran, sonuç)|

### Dokümantasyon

| URL              | Açıklama                  |
| ---------------- | ------------------------- |
| `/api/docs/`     | Swagger UI                |
| `/api/redoc/`    | ReDoc                     |
| `/api/schema/`   | OpenAPI şeması (ham)      |
| `/admin/`        | Django yönetim paneli     |

> Hazır istekler için `Sport_Analysis_API_v1.postman_collection.json` dosyasını Postman'e içe aktarabilirsiniz.

---

## Proje Yapısı

```
sport-analysis/
├── backend/
│   ├── config/                 # Django ayarları, kök URL'ler, WSGI
│   │   └── settings/           # base.py + development.py
│   └── apps/
│       ├── core/               # Ortak yardımcılar (TimeStampedModel vb.)
│       └── data_import/        # Modeller, ViewSet'ler, import komutu
│           └── management/commands/import_football_data.py
├── frontend/                   # React + TypeScript + Vite uygulaması
│   └── src/                    # api, components, features, routes, stores ...
├── docker-compose.yml          # PostgreSQL 16
├── .env.example                # Ortam değişkenleri şablonu
└── Sport_Analysis_API_v1.postman_collection.json
```

---

## Ortam Değişkenleri

`.env.example` dosyasını `.env` olarak kopyalayın ve değerleri ayarlayın:

| Değişken                | Açıklama                          | Varsayılan                       |
| ----------------------- | -------------------------------- | -------------------------------- |
| `POSTGRES_DB`           | Veritabanı adı                   | `sport_analysis`                 |
| `POSTGRES_USER`         | Veritabanı kullanıcısı           | `sport_user`                     |
| `POSTGRES_PASSWORD`     | Veritabanı parolası              | —                                |
| `POSTGRES_HOST`         | Veritabanı sunucusu              | `localhost`                      |
| `POSTGRES_PORT`         | Veritabanı portu                 | `5432`                           |
| `DJANGO_SECRET_KEY`     | Django gizli anahtarı            | —                                |
| `DJANGO_DEBUG`          | Hata ayıklama modu               | `True`                           |
| `DJANGO_SETTINGS_MODULE`| Aktif ayar modülü                | `config.settings.development`    |

Frontend için (`frontend/.env`):

| Değişken             | Açıklama            | Varsayılan                       |
| -------------------- | ------------------- | -------------------------------- |
| `VITE_API_BASE_URL`  | API kök adresi      | `http://127.0.0.1:8000/api/v1`   |
| `VITE_APP_NAME`      | Uygulama adı        | `Sport Analysis`                 |

---

## Katkıda Bulunma

1. Bir branch açın (`git checkout -b feature/özellik-adı`).
2. Değişikliklerinizi commit'leyin.
3. Backend için kod stiline, frontend için ESLint + Prettier kurallarına uyun (`npm run lint`).
4. Bir Pull Request açın.

---

> Maç verileri [football-data.co.uk](https://www.football-data.co.uk/) tarafından sağlanmaktadır.
