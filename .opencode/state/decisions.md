# Architecture Decision Records

> Bu dosya projede alınan önemli mimari ve teknik kararları kronolojik olarak kayıt altına tutar.
> Her önemli karar (teknoloji seçimi, pattern değişikliği, yapı değişikliği) burada belgelenmeli.
> Kararlar geri dönülemez veya maliyetli oldukları için bu kayıt kritik öneme sahiptir.
> Son güncelleme: 2026-03-23

<!--
## KARAR FORMATI

Her yeni karar aşağıdaki formatta en üste (### Kararlar başlığının hemen altına) eklenmelidir:

### ADR-XXX: Karar Başlığı
- **Tarih**: YYYY-MM-DD
- **Durum**: Kabul Edildi | Değiştirildi | İptal Edildi
- **Karar veren**: Architect / Backend Dev / Frontend Dev / PM
- **Bağlam**: Neden bu karar gerekli oldu? Hangi problem çözülüyor?
- **Karar**: Ne yapılmasına karar verildi?
- **Alternatifler**:
  1. Alternatif A → Neden reddedildi
  2. Alternatif B → Neden reddedildi
- **Sonuçlar**: Bu kararın etkileri neler? Trade-off'lar neler?
- **İlgili dosyalar**: Etkilenen dosyalar veya modüller

-->

---

## Kararlar

### ADR-006: Frontend Mimari ve Teknoloji Kararlari
- **Tarih**: 2026-03-23
- **Durum**: Kabul Edildi
- **Karar veren**: Architect
- **Baglam**: Backend API (DRF) tamamlandi, simdi 235K+ mac verisini goruntuleyen premium, mobil uyumlu bir frontend gerekiyor. Kullanici "cok premium, mobil uyumlu ve kullanisli bir arayuz" talep etti.
- **Karar**:
  - **Build tool**: Vite 8 (HMR, hizli build, native ESM)
  - **UI**: React 19 + TypeScript 5.9 strict mode
  - **CSS**: Tailwind CSS 4 (CSS-first yapilandirma, @theme ile ozel renk paleti)
  - **State**: Server state -> TanStack Query v5 (query key factory pattern), Client state -> Zustand (persist middleware)
  - **Routing**: React Router 7 + React.lazy code splitting
  - **HTTP**: Axios ile interceptor (hata yonetimi), API response envelope unwrap
  - **Mimari**: Feature-based klasor yapisi (dashboard/, leagues/, matches/, teams/), barrel exports, composition over inheritance
  - **Component sistemi**: cva (class-variance-authority) ile variant pattern, forwardRef, cn() utility (clsx + tailwind-merge)
  - **Auth**: Su an yok (public read-only API), ileride JWT eklenecek
  - **Tema**: Premium acik tema (brand-600 mavi, surface palette slate tonlari, ozel shadow/radius/animasyon)
- **Alternatifler**:
  1. Next.js → SSR gereksiz, Vite daha hafif
  2. Material UI / Ant Design → Ozel premium gorunum icin Tailwind daha esnek
  3. Redux Toolkit → Zustand daha az boilerplate, server state TanStack Query'de
  4. SWR → TanStack Query daha zengin (mutation, optimistic update, devtools)
  5. CSS Modules → Tailwind ile utility-first daha hizli gelistirme
- **Sonuclar**: Hizli build (335ms), iyi code splitting (6 lazy chunk), 0 TypeScript hatasi. Tailwind v4 CSS-first yapilandirma yeni ve dokumantasyonu sinirli ama calisiyor. Premium gorunum icin ozel @theme tanimlandi.
- **Ilgili dosyalar**: `frontend/` tum dizin, `vite.config.ts`, `tsconfig.app.json`, `src/index.css`

### ADR-005: REST API Tasarimi ve DRF Yapilandirmasi
- **Tarih**: 2026-03-23
- **Durum**: Kabul Edildi
- **Karar veren**: Architect
- **Bağlam**: Veritabanındaki 3M+ kayıtlık futbol verisini frontend ve potansiyel üçüncü parti tüketicilere sunmak için RESTful API gerekiyordu. API tasarım kararları (URL yapısı, response formatı, pagination, filtreleme, dokümantasyon) projenin geri kalanını etkileyen temel kararlardır.
- **Karar**:
  - **URL yapısı**: `/api/v1/{resource}/` (URL-based versioning)
  - **Response formatı**: Tutarlı sarmalayıcı — başarı: `{"status":"success","data":...,"meta":...}`, hata: `{"status":"error","message":"...","code":"..."}`
  - **Pagination**: PageNumberPagination (varsayılan 50, max 200). Cursor-based yerine offset-based tercih edildi.
  - **Serializer stratejisi**: List (hafif) / Detail (tam) ayrımı. Sadece read-only.
  - **ViewSet**: Vanilla `ViewSet` + Selector pattern — view'da ORM kodu yok.
  - **Auth**: Şu an AllowAny (public read-only API). JWT auth ileride eklenecek.
  - **Docs**: drf-spectacular ile OpenAPI 3.0, Swagger UI, ReDoc.
  - **Custom renderer/exception handler**: Tutarlı response formatı.
- **Alternatifler**:
  1. ModelViewSet → Write endpoint'leri şu an gereksiz, service/selector pattern'i bozar
  2. Cursor-based pagination → Frontend sayfa navigasyonu zorlaşır
  3. GraphQL → Ekstra karmaşıklık, REST yeterli
- **Sonuçlar**: Read-only API hızlıca kullanılabilir. Selector pattern ile N+1 query riski minimize edildi. Maç detay endpoint'i tek istekte tüm nested veriyi döner.
- **İlgili dosyalar**: `config/settings/base.py`, `config/urls.py`, `apps/core/{pagination,exceptions,renderers}.py`, `apps/data_import/{selectors,serializers,views,urls}.py`

### ADR-004: Normalize Edilmiş Bahis Oranları Şeması
- **Tarih**: 2026-03-23
- **Durum**: Kabul Edildi
- **Karar veren**: Architect
- **Bağlam**: football-data.co.uk CSV dosyalarında bahis oranları "geniş" formatta (her bahisçi x market x açılış/kapanış bir sütun). Bu, dönemler arasında 7-121 sütun arasında değişen yapı üretiyor. Veritabanında bunu nasıl saklayacağımıza karar vermemiz gerekiyordu.
- **Karar**: Normalize edilmiş MatchOdds modeli kullanılacak — her satır bir (match, bookmaker, market_type, is_closing) kombinasyonunu temsil eder:
  - `market_type` choices: `1X2`, `OU25`, `AH`
  - `is_closing` boolean: Açılış vs kapanış oranı ayrımı
  - `outcome_1`, `outcome_x`, `outcome_2`: Esnek outcome sütunları (market türüne göre anlam değişir)
  - `handicap_value`: Sadece AH marketi için
  - UNIQUE constraint: `(match, bookmaker, market_type, is_closing)`
  - Ayrıca `MarketAggregate` modeli: market max/avg değerleri (match, market_type, is_closing) başına
- **Alternatifler**:
  1. Geniş (wide) format → Her bahisçi ve market için ayrı sütun: 120+ sütunlu tek tablo, NULL'larla dolu, yeni bahisçi eklemek migration gerektirir
  2. JSON alanı → Esnek ama sorgulama zorluğu, indeksleme yok, type-safety yok
  3. EAV (Entity-Attribute-Value) → Aşırı normalize, JOIN maliyeti çok yüksek
- **Sonuçlar**: Normalizasyon sorgu esnekliği sağlıyor (bahisçi/market bazında filtreleme, aggregate), yeni bahisçi ekleme migration gerektirmiyor. Trade-off: Tek maç için tüm oranları çekmek JOIN gerektirir, satır sayısı fazla (~2M+ odds kaydı 235K maç için). Bulk_create ile performans sorunsuz.
- **İlgili dosyalar**: `apps/data_import/models.py` (MatchOdds, MarketAggregate), `apps/data_import/services.py`

### ADR-003: Futbol Veri Toplama Stratejisi ve Kaynak Seçimi
- **Tarih**: 2026-03-22
- **Durum**: Kabul Edildi
- **Karar veren**: Architect
- **Bağlam**: Proje, oynanmış futbol maçları verilerini mümkün olan en eski tarihten bugüne kadar internetten ücretsiz olarak çekmeyi gerektiriyor. 14+ kaynak araştırıldı ve karşılaştırıldı.
- **Karar**: 3 katmanlı veri toplama stratejisi:
  - **Birincil:** football-data.co.uk (CSV) → 1993'ten bugüne, 38 lig, skor + istatistik + odds, rate limit yok
  - **Zenginleştirme:** football-data.org (REST API) → Takım/kadro detayları, 12 lig ücretsiz, 10 istek/dk
  - **Doğrulama/Yedek:** OpenFootball (GitHub JSON) → CC0 lisans, çapraz doğrulama
  - **İleri analiz (Faz 2):** StatsBomb Open Data → Event-level veri, xG/xA
  - Pipeline: Django app (`data_import`) + Celery periodic tasks ile otomasyon
  - İlk yükleme `manage.py` komutu, sonra haftalık/günlük Celery beat
- **Alternatifler**:
  1. Tek kaynak (sadece API) → Rate limit nedeniyle tarihsel veri çekimi çok yavaş (günler sürer)
  2. Web scraping ağırlıklı (FBref, Transfermarkt) → Yasal risk yüksek, anti-bot korumaları, kırılgan
  3. Ücretli API (RapidAPI, Opta) → Bütçe yok, ücretsiz plan çok kısıtlı (100 istek/gün)
  4. Sadece Kaggle veri setleri → Statik, güncellenmiyor, tutarlılık garantisi yok
- **Sonuçlar**: Güvenilir, yasal ve sürdürülebilir bir veri pipeline'ı. football-data.co.uk kapanırsa en büyük risk; OpenFootball yedek olarak bu riski azaltır. Team name resolution karmaşıklığı teknik borç olabilir.
- **İlgili dosyalar**: `apps/data_import/`, `apps/matches/models.py`, `apps/matches/` (henüz oluşturulmadı)

### ADR-001: Proje Teknoloji Stack'i Belirlenmesi
- **Tarih**: 2026-03-22
- **Durum**: Kabul Edildi
- **Karar veren**: Architect
- **Bağlam**: Yeni bir spor analiz platformu geliştiriliyor. Geliştirici Python/Django ekosisteminde yetkin, frontend için React kullanılacak.
- **Karar**: Backend'de Django + DRF, frontend'de React + TypeScript + Vite + Tailwind CSS stack'i kullanılacak. State yönetimi için server state → TanStack Query, client state → Zustand ayrımı yapılacak.
- **Alternatifler**:
  1. FastAPI (backend) → Django'nun admin panel, ORM olgunluğu ve ekosistem genişliği tercih edildi
  2. Next.js (frontend) → SSR gerekliliği şu an yok, Vite + React daha hafif ve esnek
  3. Redux (state) → Zustand daha az boilerplate, TanStack Query server state'i zaten yönetiyor
- **Sonuçlar**: Olgun ve stabil bir stack. Django'nun monolitik yapısı ileride microservice'e geçişi zorlaştırabilir ama şu an YAGNI prensibi uygulanıyor.

### ADR-002: State Dosyaları ile Proje Durumu Takibi
- **Tarih**: 2026-03-22
- **Durum**: Kabul Edildi
- **Karar veren**: Architect
- **Bağlam**: Agent'lar her çağrıda projenin güncel durumunu bilmiyor. Tüm dosyaları okumak context window'u gereksiz tüketiyor.
- **Karar**: `.opencode/state/` altında kompakt state dosyaları tutulacak. Her agent görevinin sonunda ilgili state dosyasını güncelleyecek. Agent'lar göreve başlarken ilgili state dosyasını okuyarak minimum token ile projenin durumunu anlayacak.
- **Alternatifler**:
  1. Her seferinde codebase tarama → Yavaş, token israfı
  2. Tek büyük state dosyası → Çok büyür, bakımı zor, ilgisiz bilgi token harcar
  3. Otomatik AST analizi → Karmaşık, hata payı yüksek
- **Sonuçlar**: Manuel güncelleme gerektiriyor (agent'ların disiplini kritik). Ama context window optimizasyonu ve agent farkındalığı açısından en verimli yol.

<!--
YENİ KARAR EKLERKEN:
1. ADR numarasını bir artır
2. Bu yorum bloğunun hemen üstüne ekle (en yenisi en üstte)
3. Tüm alanları doldur, özellikle "Alternatifler" ve "Sonuçlar" kısımlarını atla
-->
