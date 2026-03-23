# Frontend State

> Bu dosya projenin frontend tarafının güncel durumunu yansıtır.
> Her frontend değişikliğinde (yeni component, page, hook, store vb.) bu dosya güncellenmelidir.
> Son güncelleme: ---

## Sayfalar (Routes)

<!--
Her yeni sayfa/route eklendiğinde güncelle.
Agent'ın "hangi sayfalar var, hangi component'i render ediyor" sorusunu cevaplaması için.
-->

```
Henüz sayfa oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

| Path | Sayfa Component | Auth | Açıklama |
|------|-----------------|------|----------|
| `/login` | `LoginPage` | Hayır | Giriş sayfası |
| `/` | → redirect `/dashboard` | Evet | Ana sayfa yönlendirme |
| `/dashboard` | `DashboardPage` | Evet | Özet panel |
| `/matches` | `MatchListPage` | Evet | Maç listesi |
| `/matches/:id` | `MatchDetailPage` | Evet | Maç detayı |
| `/teams` | `TeamListPage` | Evet | Takım listesi |
| `/teams/:id` | `TeamDetailPage` | Evet | Takım detayı |
-->

---

## Features (Modüller)

<!--
Her feature klasörü oluşturulduğunda güncelle.
Feature'ın içerdiği component'ler, hook'lar ve ne iş yaptığı.
-->

```
Henüz feature oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### auth (`src/features/auth/`)
- **Amaç**: Kimlik doğrulama (login, register, logout, token refresh)
- **Components**: LoginForm, RegisterForm, AuthGuard
- **Hooks**: useLogin, useRegister, useLogout
- **Sayfalar**: LoginPage, RegisterPage

### dashboard (`src/features/dashboard/`)
- **Amaç**: Ana panel, özet istatistikler, son aktiviteler
- **Components**: StatCard, RecentMatches, UpcomingMatches, SeasonChart
- **Hooks**: useDashboardStats
- **Sayfalar**: DashboardPage

### matches (`src/features/matches/`)
- **Amaç**: Maç yönetimi (listeleme, detay, oluşturma, filtreleme)
- **Components**: MatchList, MatchCard, MatchForm, MatchFilters, MatchDetail, ScoreBoard
- **Hooks**: useMatches, useMatch, useCreateMatch, useCompleteMatch
- **Sayfalar**: MatchListPage, MatchDetailPage
-->

---

## Paylaşılan UI Component'leri

<!--
src/components/ altındaki paylaşılan bileşenler.
Yenisi eklendikçe güncelle. Agent'ın "bu UI elemanı zaten var mı" sorusuna cevap vermesi için.
-->

```
Henüz component oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### ui/ (Atomik)
| Component | Props | Açıklama |
|-----------|-------|----------|
| `Button` | variant, size, isLoading, leftIcon, rightIcon | Temel buton (cva ile variant'lı) |
| `Input` | error, leftAddon, rightAddon | Form input alanı |
| `Select` | options, error, placeholder | Dropdown seçici |
| `Badge` | variant, size | Durum etiketi |
| `Card` | padding, shadow | Kart konteyneri |
| `Skeleton` | width, height, rounded | Loading placeholder |
| `Avatar` | src, fallback, size | Kullanıcı/takım avatarı |

### common/ (Bileşik)
| Component | Props | Açıklama |
|-----------|-------|----------|
| `DataTable` | columns, data, sortable, pagination | Veri tablosu |
| `Modal` | isOpen, onClose, title, size | Modal dialog |
| `ConfirmDialog` | isOpen, onConfirm, onCancel, message | Onay dialogu |
| `EmptyState` | title, description, action | Boş durum gösterimi |
| `ErrorBoundary` | fallback | React error boundary |
| `LoadingSpinner` | size | Yükleme göstergesi |
| `Pagination` | currentPage, totalPages, onPageChange | Sayfalama |

### layout/
| Component | Açıklama |
|-----------|----------|
| `AppLayout` | Ana layout (sidebar + header + content) |
| `Header` | Üst menü (kullanıcı bilgisi, bildirimler) |
| `Sidebar` | Yan menü (navigasyon) |
| `Footer` | Alt bilgi |
-->

---

## Zustand Store'ları

<!--
Her store eklendiğinde/değiştirildiğinde güncelle.
State shape'i ve action'ları listele.
-->

```
Henüz store oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### authStore (`src/stores/authStore.ts`)
- **State**: user, accessToken, refreshToken, isAuthenticated
- **Actions**: setAuth, logout, refreshAccessToken, updateUser
- **Persist**: accessToken, refreshToken (localStorage)

### uiStore (`src/stores/uiStore.ts`)
- **State**: sidebarOpen, theme, locale
- **Actions**: toggleSidebar, setTheme, setLocale
- **Persist**: theme, locale (localStorage)
-->

---

## API Endpoint Fonksiyonları

<!--
src/api/endpoints/ altındaki dosyalar ve içerdikleri fonksiyonlar.
Agent'ın "bu API çağrısı zaten tanımlı mı" sorusuna cevap vermesi için.
-->

```
Henüz API endpoint fonksiyonu oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### auth.ts (`src/api/endpoints/auth.ts`)
- `login(email, password)` → POST `/auth/login/`
- `register(data)` → POST `/auth/register/`
- `refreshToken(refreshToken)` → POST `/auth/token/refresh/`
- `logout()` → POST `/auth/logout/`

### matches.ts (`src/api/endpoints/matches.ts`)
- `getMatches(filters)` → GET `/matches/`
- `getMatch(id)` → GET `/matches/{id}/`
- `createMatch(data)` → POST `/matches/`
- `updateMatch(id, data)` → PUT `/matches/{id}/`
- `deleteMatch(id)` → DELETE `/matches/{id}/`
- `completeMatch(id, data)` → POST `/matches/{id}/complete/`
-->

---

## TanStack Query Hook'ları

<!--
Mevcut query key factory'leri ve hook'lar.
Cache invalidation stratejisini anlamak için.
-->

```
Henüz hook oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### matchKeys (`src/features/matches/hooks/useMatches.ts`)
- `all` → ["matches"]
- `lists()` → ["matches", "list"]
- `list(filters)` → ["matches", "list", filters]
- `details()` → ["matches", "detail"]
- `detail(id)` → ["matches", "detail", id]

**Hooks:**
- `useMatches(filters)` → Liste sorgusu (staleTime: 30s)
- `useMatch(id)` → Detay sorgusu
- `useCreateMatch()` → Mutation → invalidates: lists()
- `useCompleteMatch()` → Mutation → invalidates: detail(id), lists() [optimistic update]
-->

---

## Global Custom Hook'lar

```
Henüz global hook oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### src/hooks/
| Hook | Açıklama |
|------|----------|
| `useDebounce(value, delay)` | Değeri geciktirir (arama inputları için) |
| `useMediaQuery(query)` | CSS media query kontrolü |
| `useLocalStorage(key, initial)` | localStorage ile senkron state |
| `useClickOutside(ref, handler)` | Dışarı tıklama algılama |
| `useDocumentTitle(title)` | Sayfa başlığını güncelleme |
-->

---

## TypeScript Tipleri (Global)

```
Henüz global tip tanımı oluşturulmadı.
```

<!--
ÖRNEK FORMAT:

### src/types/common.ts
- `ApiResponse<T>` → { status, data, meta? }
- `ApiErrorResponse` → { status, message, errors?, code }
- `PaginationMeta` → { page, pageSize, totalCount, totalPages }
- `PaginatedResponse<T>` → ApiResponse<T[]>
- `EntityId` → number

### src/types/env.d.ts
- `VITE_API_BASE_URL` → Backend API base URL
- `VITE_APP_NAME` → Uygulama adı
-->

---

## Bağımlılıklar (Önemli Notlar)

<!--
package.json'a eklenen önemli kütüphaneler ve neden eklendiği.
Her yeni kütüphanede güncelle.
-->

```
Henüz bağımlılık kurulmadı.
```

<!--
ÖRNEK FORMAT:

| Paket | Versiyon | Amaç |
|-------|----------|------|
| react | 19.x | UI kütüphanesi |
| typescript | 5.x | Tip güvenliği |
| @tanstack/react-query | 5.x | Server state yönetimi |
| zustand | 5.x | Client state yönetimi |
| axios | 1.x | HTTP client |
| react-router-dom | 7.x | Routing |
| react-hook-form | 7.x | Form yönetimi |
| zod | 3.x | Schema validation |
| tailwindcss | 4.x | CSS framework |
| class-variance-authority | 0.x | Component variant'ları |
| clsx | 2.x | Conditional classes |
| tailwind-merge | 2.x | Tailwind class merge |
| recharts | 2.x | Grafik ve chart |
| lucide-react | 0.x | İkon seti |
-->
