# Frontend State

> Bu dosya projenin frontend tarafinin guncel durumunu yansitir.
> Her frontend degisikliginde (yeni component, page, hook, store vb.) bu dosya guncellenmelidir.
> Son guncelleme: 2026-03-23

## Sayfalar (Routes)

| Path | Sayfa Component | Auth | Aciklama |
|------|-----------------|------|----------|
| `/` | `DashboardPage` | Hayir | Ozet panel (istatistikler + son maclar) |
| `/leagues` | `LeaguesPage` | Hayir | Lig listesi (ulke filtreli) |
| `/matches` | `MatchListPage` | Hayir | Mac listesi (filtreli, sayfalamali) |
| `/matches/:id` | `MatchDetailPage` | Hayir | Mac detayi (skor, istatistik, oranlar) |
| `/teams` | `TeamsPage` | Hayir | Takim listesi (arama, ulke filtreli) |
| `*` | → redirect `/` | - | 404 yonlendirme |

---

## Features (Moduller)

### dashboard (`src/features/dashboard/`)
- **Amac**: Ana panel, ozet istatistikler, son maclar
- **Components**: StatsGrid, RecentMatchesTable
- **Hooks**: useDashboardStats, useRecentMatches
- **Sayfalar**: DashboardPage

### leagues (`src/features/leagues/`)
- **Amac**: Lig listeleme ve filtreleme
- **Components**: LeagueCard
- **Hooks**: useLeagues, useLeague, useCountries
- **Sayfalar**: LeaguesPage

### matches (`src/features/matches/`)
- **Amac**: Mac listeleme, filtreleme ve detay goruntuleme
- **Components**: MatchFilters, MatchDetailStats, MatchDetailOdds
- **Hooks**: useMatches, useMatch
- **Sayfalar**: MatchListPage, MatchDetailPage

### teams (`src/features/teams/`)
- **Amac**: Takim listeleme ve arama
- **Components**: (inline card in TeamsPage)
- **Hooks**: useTeams, useTeam
- **Sayfalar**: TeamsPage

---

## Paylasilan UI Component'leri

### ui/ (Atomik)
| Component | Props | Aciklama |
|-----------|-------|----------|
| `Button` | variant(6), size(6), isLoading, leftIcon, rightIcon | cva ile variant'li buton |
| `Input` | error, leftAddon, rightAddon, label | Form input alani |
| `Select` | options, error, label, placeholder | Dropdown secici |
| `Badge` | variant(6), size(3) | Durum etiketi |
| `Card` | hover, padding(none/sm/md/lg) | Kart konteyneri |
| `CardHeader/Title/Description/Content` | - | Card alt bileşenleri |
| `Skeleton` | width, height, rounded | Loading placeholder |
| `StatCard` | title, value, icon, description, trend | Dashboard istatistik karti |

### common/ (Bilesik)
| Component | Props | Aciklama |
|-----------|-------|----------|
| `DataTable` | columns, data, keyExtractor, sortKey, onSort, onRowClick | Generic veri tablosu |
| `EmptyState` | icon, title, description, action | Bos durum gosterimi |
| `ErrorBoundary` | fallback | React error boundary |
| `LoadingSpinner` | size(sm/md/lg), text | Yukleme gostergesi |
| `Pagination` | currentPage, totalPages, onPageChange | Sayfalama |
| `PageHeader` | title, description, actions | Sayfa baslik alani |

### layout/
| Component | Aciklama |
|-----------|----------|
| `AppLayout` | Ana layout (sidebar + header + Outlet) |
| `Header` | Ust menu (hamburger, sayfa basligi, arama placeholder) |
| `Sidebar` | Yan menu (collapse edilebilir, mobil responsive) |

---

## Zustand Store'lari

### uiStore (`src/stores/uiStore.ts`)
- **State**: sidebarOpen, sidebarCollapsed, theme
- **Actions**: toggleSidebar, setSidebarOpen, toggleSidebarCollapsed, setTheme
- **Persist**: sidebarCollapsed, theme (localStorage)

---

## API Endpoint Fonksiyonlari

### countries.ts (`src/api/endpoints/countries.ts`)
- `countryApi.getAll()` → GET `/countries/`
- `countryApi.getById(id)` → GET `/countries/{id}/`

### leagues.ts (`src/api/endpoints/leagues.ts`)
- `leagueApi.getAll(filters?)` → GET `/leagues/`
- `leagueApi.getById(id)` → GET `/leagues/{id}/`

### seasons.ts (`src/api/endpoints/seasons.ts`)
- `seasonApi.getAll()` → GET `/seasons/`
- `seasonApi.getById(id)` → GET `/seasons/{id}/`

### teams.ts (`src/api/endpoints/teams.ts`)
- `teamApi.getAll(filters?)` → GET `/teams/`
- `teamApi.getById(id)` → GET `/teams/{id}/`

### bookmakers.ts (`src/api/endpoints/bookmakers.ts`)
- `bookmakerApi.getAll(isActive?)` → GET `/bookmakers/`
- `bookmakerApi.getById(id)` → GET `/bookmakers/{id}/`

### matches.ts (`src/api/endpoints/matches.ts`)
- `matchApi.getAll(filters?)` → GET `/matches/`
- `matchApi.getById(id)` → GET `/matches/{id}/`

---

## TanStack Query Hook'lari

### dashboardKeys (`src/features/dashboard/hooks/useDashboardData.ts`)
- `all` → ["dashboard"]
- `stats()` → ["dashboard", "stats"]
- `recentMatches()` → ["dashboard", "recent-matches"]
**Hooks:** useDashboardStats (6 paralel sorgu), useRecentMatches (staleTime: 60s)

### leagueKeys (`src/features/leagues/hooks/useLeagues.ts`)
- `all` → ["leagues"], `list(filters)` → ["leagues", "list", filters], `detail(id)` → ["leagues", "detail", id]
**Hooks:** useLeagues, useLeague, useCountries

### matchKeys (`src/features/matches/hooks/useMatches.ts`)
- `all` → ["matches"], `list(filters)` → ["matches", "list", filters], `detail(id)` → ["matches", "detail", id]
**Hooks:** useMatches (staleTime: 30s, placeholderData), useMatch

### teamKeys (`src/features/teams/hooks/useTeams.ts`)
- `all` → ["teams"], `list(filters)` → ["teams", "list", filters], `detail(id)` → ["teams", "detail", id]
**Hooks:** useTeams (staleTime: 30s, placeholderData), useTeam

---

## Global Custom Hook'lar

| Hook | Aciklama |
|------|----------|
| `useDebounce(value, delay)` | Degeri geciktirir (arama inputlari icin) |
| `useMediaQuery(query)` | CSS media query kontrolu |
| `useDocumentTitle(title)` | Sayfa basligini guncelleme |

---

## TypeScript Tipleri (Global)

### src/types/common.ts
- `ApiResponse<T>` → { status, data, meta? }
- `ApiErrorResponse` → { status, message, errors?, code }
- `PaginationMeta` → { page, page_size, total_count, total_pages }
- `PaginatedResponse<T>` → ApiResponse<T[]>
- `EntityId` → number
- `SelectOption` → { value, label }

### src/types/models.ts
- Country, LeagueSummary, LeagueDetail, Season, TeamSummary, TeamDetail
- Bookmaker, MatchSummary, MatchStatistics, MatchOdds, MarketAggregate, MatchDetail
- MatchFilters, TeamFilters, LeagueFilters

### src/types/env.d.ts
- `VITE_API_BASE_URL`, `VITE_APP_NAME`

---

## Bagimliliklar (Onemli Notlar)

| Paket | Versiyon | Amac |
|-------|----------|------|
| react | 19.2.4 | UI kutuphanesi |
| react-dom | 19.2.4 | React DOM renderer |
| typescript | ~5.9.3 | Tip guvenligi |
| vite | 8.0.1 | Build tool |
| tailwindcss | 4.2.2 | CSS framework (v4 - CSS-first) |
| @tailwindcss/vite | 4.2.2 | Vite icin Tailwind plugin |
| @tanstack/react-query | 5.95.0 | Server state yonetimi |
| zustand | 5.0.12 | Client state yonetimi |
| axios | 1.13.6 | HTTP client |
| react-router-dom | 7.13.1 | Routing |
| react-hook-form | 7.72.0 | Form yonetimi |
| @hookform/resolvers | 5.2.2 | Zod resolver |
| zod | 4.3.6 | Schema validation |
| class-variance-authority | 0.7.1 | Component variant'lari |
| clsx | 2.1.1 | Conditional classes |
| tailwind-merge | 3.5.0 | Tailwind class merge |
| recharts | 3.8.0 | Grafik ve chart |
| lucide-react | 0.577.0 | Ikon seti |
| prettier | 3.8.1 | Kod formatlama |
| eslint | 9.39.4 | Kod linting |
| @tanstack/eslint-plugin-query | 5.95.0 | TanStack Query linting |
