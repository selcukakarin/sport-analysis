# AI Agent & State Mimarisi

Bu proje, OpenCode agent'ları ve kalıcı state dosyaları ile geliştirilmektedir. Bu doküman, sistemin nasıl çalıştığını açıklar.

---

## Genel Bakış

```
┌─────────────────────────────────────────────────────────────┐
│                      .opencode/                             │
│                                                             │
│   ┌─────────────┐              ┌─────────────┐              │
│   │   agents/   │───── okur ──▶│   state/    │              │
│   │             │◀── günceller─│             │              │
│   │ Kurallar &  │              │ Projenin    │              │
│   │ Standartlar │              │ Güncel      │              │
│   │ (Değişmez)  │              │ Durumu      │              │
│   │             │              │ (Canlı)     │              │
│   └─────────────┘              └─────────────┘              │
└─────────────────────────────────────────────────────────────┘
```

**Agent dosyaları** = Ne yapılacağını ve nasıl yapılacağını tanımlar. Nadiren değişir.
**State dosyaları** = Projenin şu anki durumunu tutar. Her görevde güncellenir.

---

## Agent'lar

6 agent, projenin farklı alanlarından sorumludur:

```
                        ┌──────────────┐
                        │  Architect   │
                        │  Mimari &    │
                        │  Tasarım     │
                        └──────┬───────┘
                               │ yönlendirir
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
     ┌────────────────┐ ┌──────────────┐ ┌──────────────────┐
     │  Backend Dev   │ │ Frontend Dev │ │ Project Manager  │
     │  Python/Django │ │ React/TS     │ │ Planlama &       │
     │  DRF/Celery    │ │ Tailwind     │ │ Koordinasyon     │
     └───────┬────────┘ └──────┬───────┘ └──────────────────┘
             ▼                 ▼
     ┌────────────────┐ ┌──────────────┐
     │ Backend Test   │ │Frontend Test │
     │ pytest         │ │ Vitest/RTL   │
     └────────────────┘ └──────────────┘
```

### Kısa Tanımlar

| Agent | Dosya | Sorumluluk |
|-------|-------|------------|
| **Architect** | `agents/architect.md` | Teknoloji seçimi, klasör yapısı, API tasarımı, performans stratejisi, mimari kararlar |
| **Backend Dev** | `agents/backend-dev.md` | Django model/service/selector/serializer/view yazımı, Celery task'lar |
| **Frontend Dev** | `agents/frontend-dev.md` | React component'ler, TanStack Query hook'lar, Zustand store'lar, form & routing |
| **Project Manager** | `agents/project-manager.md` | Sprint planlama, görev yönetimi, risk takibi, ilerleme raporlama |
| **Backend Test** | `agents/backend-test.md` | pytest ile model/service/view/permission testleri, factory pattern |
| **Frontend Test** | `agents/frontend-test.md` | Vitest + RTL ile component/hook/store testleri, MSW ile API mocking |

---

## State Dosyaları

5 state dosyası, projenin canlı hafızasını oluşturur:

```
state/
├── project.md      Genel durum, altyapı checklist, teknik borç
├── backend.md      Modeller, endpoint'ler, servisler, selector'lar
├── frontend.md     Sayfalar, component'ler, hook'lar, store'lar
├── decisions.md    Mimari kararlar kaydı (ADR formatı)
└── tasks.md        Görev durumları, sprint bilgisi
```

### Her Dosya Ne Tutar?

```
┌─ project.md ──────────────────────────────────────────────┐
│  Teknoloji versiyonları    [Django 5.1.4 ✓, React 19 ✓]  │
│  Altyapı checklist         [x] JWT Auth  [ ] Docker       │
│  Bilinen sorunlar          N+1 query MatchListView        │
│  Klasör yapısı (güncel)    backend/ frontend/ docker/     │
└───────────────────────────────────────────────────────────┘

┌─ backend.md ──────────────────────────────────────────────┐
│  Django Apps               accounts, matches, teams       │
│  Modeller                  User, Match, Team, Player      │
│  API Endpoints             GET/POST /api/v1/matches/ ...  │
│  Servisler                 MatchService.create_match()    │
│  Selector'lar              MatchSelector.get_upcoming()   │
│  Celery Tasks              calculate_team_analytics()     │
│  Ortam Değişkenleri        DJANGO_SECRET_KEY, DB_URL ...  │
└───────────────────────────────────────────────────────────┘

┌─ frontend.md ─────────────────────────────────────────────┐
│  Sayfalar (Routes)         /dashboard, /matches, /teams   │
│  Features                  auth, dashboard, matches       │
│  UI Component'ler          Button, Input, Modal, Card     │
│  Zustand Store'lar         authStore, uiStore             │
│  API Fonksiyonları         matchApi.getMatches()          │
│  TanStack Query Hooks      useMatches(), useMatch()       │
│  Global Hooks              useDebounce(), useMediaQuery() │
│  TypeScript Tipleri        ApiResponse<T>, Match, Team    │
└───────────────────────────────────────────────────────────┘

┌─ decisions.md ────────────────────────────────────────────┐
│  ADR-001  Teknoloji stack belirlendi                      │
│  ADR-002  State dosya mimarisi kabul edildi                │
│  ADR-...  [yeni kararlar en üste eklenir]                 │
└───────────────────────────────────────────────────────────┘

┌─ tasks.md ────────────────────────────────────────────────┐
│  Aktif Sprint              Sprint #1 (25 Mar - 07 Apr)    │
│  Devam Eden                TASK-003 Match CRUD %60        │
│  Bekleyen                  TASK-005 Docker Compose        │
│  Bloklanmış                TASK-010 API key bekleniyor    │
│  Tamamlanan                TASK-001, TASK-002             │
└───────────────────────────────────────────────────────────┘
```

---

## State Protokolü

Her agent aynı döngüyü izler:

```
    ┌──────────────────────────────────────────────┐
    │            Agent Çağrılır                     │
    └──────────────────┬───────────────────────────┘
                       ▼
    ┌──────────────────────────────────────────────┐
    │  1. State dosyalarını oku         (ZORUNLU)  │
    │     → Projenin güncel durumunu öğren         │
    │     → Neyin var, neyin yok, ne değişmiş      │
    └──────────────────┬───────────────────────────┘
                       ▼
    ┌──────────────────────────────────────────────┐
    │  2. Görevi gerçekleştir                      │
    │     → Kod yaz / plan oluştur / test yaz      │
    │     → State bilgisiyle tutarlı çalış          │
    └──────────────────┬───────────────────────────┘
                       ▼
    ┌──────────────────────────────────────────────┐
    │  3. State dosyalarını güncelle     (ZORUNLU) │
    │     → Yaptığın değişiklikleri kaydet          │
    │     → Sonraki agent güncel bilgiyi bulsun    │
    └──────────────────────────────────────────────┘
```

### Hangi Agent Hangi State'i Okur / Günceller?

```
                    project  backend  frontend  decisions  tasks
                    ───────  ───────  ────────  ─────────  ─────
  Architect          R/W      R        R         R/W        R
  Backend Dev        R        R/W      R          -         R
  Frontend Dev       R        R        R/W        -         R
  Project Manager    R/W      R        R         R          R/W
  Backend Test       R        R        -          -         R
  Frontend Test      R        -        R          -         R

  R = Okur    W = Günceller    R/W = Hem okur hem günceller
```

---

## Neden State Dosyaları?

```
  State OLMADAN                          State İLE
  ─────────────                          ─────────

  Agent çağrılır                         Agent çağrılır
       │                                      │
       ▼                                      ▼
  "Projede ne var?"                      state/backend.md oku
       │                                      │
       ▼                                      ▼
  50+ dosya tara                         ~1000 token
  Glob, Grep, Read...                    Tüm modeller ✓
       │                                 Tüm endpoint'ler ✓
       ▼                                 Tüm servisler ✓
  ~10,000+ token                              │
  Yine de eksik kalabilir                     ▼
       │                                 Göreve başla
       ▼                                 (tam bağlam ile)
  Göreve başla
  (eksik bağlamla)


  Token maliyeti: YÜKSEK                 Token maliyeti: DÜŞÜK
  Bağlam:         EKSİK OLABİLİR        Bağlam:         TAM
  Tutarlılık:     GARANTİ YOK            Tutarlılık:     YÜKSEK
```

**3 temel fayda:**

1. **Token tasarrufu** — Dosya taramak yerine kompakt özeti oku
2. **Oturumlar arası hafıza** — Agent'lar önceki çalışmaların sonuçlarını bilir
3. **Tekrar önleme** — "Bu component zaten var mı?" sorusu anında cevaplanır

---

## Teknoloji Stack'i

Agent'ların çalıştığı teknoloji yığını:

```
┌─────────────────────────────────────────────────────────────┐
│                        BACKEND                              │
│                                                             │
│   Python 3.12+  ─▶  Django 5.x  ─▶  DRF 3.15+             │
│                                                             │
│   PostgreSQL 16+    Redis 7+    Celery 5.x                  │
│                                                             │
│   Araçlar: Ruff, pytest, drf-spectacular                    │
├─────────────────────────────────────────────────────────────┤
│                        FRONTEND                             │
│                                                             │
│   React 19+  ─▶  TypeScript 5.x  ─▶  Vite 6+              │
│                                                             │
│   Tailwind CSS 4+    TanStack Query v5    Zustand           │
│                                                             │
│   React Hook Form + Zod    Axios    Recharts                │
│                                                             │
│   Araçlar: ESLint 9, Prettier, Vitest, MSW                  │
├─────────────────────────────────────────────────────────────┤
│                        DEVOPS                               │
│                                                             │
│   Docker & Compose    Nginx    GitHub Actions               │
│                                                             │
│   Araçlar: pre-commit                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Hızlı Başlangıç

### Bir Agent'ı Nasıl Kullanırım?

OpenCode'da agent'ı çağırmak için `@agent-adı` sözdizimini kullan:

```
@architect   → Mimari karar, teknoloji seçimi, yapı tasarımı
@backend-dev → Django model, API, service yazımı
@frontend-dev → React component, hook, store yazımı
@project-manager → Görev planlama, sprint yönetimi
@backend-test → pytest ile backend test yazımı
@frontend-test → Vitest ile frontend test yazımı
```

### Tipik Kullanım Senaryoları

```
Yeni feature istiyorum
       │
       ├──▶ @project-manager   Görevi planla, alt görevlere böl
       ├──▶ @architect          API contract tasarla
       ├──▶ @backend-dev        Model + Service + API yaz
       ├──▶ @frontend-dev       Component + Hook + Sayfa yaz
       ├──▶ @backend-test       Backend testlerini yaz
       └──▶ @frontend-test      Frontend testlerini yaz
```

### State Dosyalarını Manuel Kontrol

State dosyalarına doğrudan bakarak projenin durumunu anlayabilirsin:

```
Projenin genel durumu  → .opencode/state/project.md
Backend'de ne var      → .opencode/state/backend.md
Frontend'de ne var     → .opencode/state/frontend.md
Alınmış kararlar       → .opencode/state/decisions.md
Görev durumları        → .opencode/state/tasks.md
```

---

## Dosya Haritası

```
.opencode/
├── agents/                        # Agent tanımları (kurallar)
│   ├── architect.md               #   Mimari standartlar, klasör yapısı, API tasarımı
│   ├── backend-dev.md             #   Django/DRF kod standartları, pattern'lar
│   ├── frontend-dev.md            #   React/TS/Tailwind standartları, pattern'lar
│   ├── project-manager.md         #   Görev yönetimi, sprint, risk takibi
│   ├── backend-test.md            #   pytest standartları, factory pattern
│   └── frontend-test.md           #   Vitest/RTL standartları, MSW mock'ları
│
└── state/                         # Proje durumu (canlı veri)
    ├── project.md                 #   Altyapı checklist, versiyon bilgisi
    ├── backend.md                 #   Model, endpoint, service, selector kaydı
    ├── frontend.md                #   Sayfa, component, hook, store kaydı
    ├── decisions.md               #   Mimari kararlar logu (ADR)
    └── tasks.md                   #   Görev ve sprint takibi
```
