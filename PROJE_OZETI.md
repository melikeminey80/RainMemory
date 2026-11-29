# 🌧️ RainMemory - Proje Özeti

## Genel Bakış

**RainMemory**, Türkiye'deki yağış kaynaklı taşkın ve su birikintisi olaylarını kaydetmek, haritalandırmak ve analiz etmek için geliştirilmiş bir belediye yönetim panelidir. Streamlit tabanlı bu web uygulaması, yerel yönetimlerin ve vatandaşların taşkın olaylarını sistematik olarak kaydetmesini ve tekrarlayan riskli bölgeleri belirlemesini sağlar.

## Teknik Altyapı

### Teknoloji Stack
- **Frontend/Backend**: Streamlit 1.40+
- **Veritabanı**: SQLite3
- **Veri İşleme**: Pandas 2.2+
- **Harita Görselleştirme**: Folium 0.17+, Streamlit-Folium 0.24+
- **Hava Durumu API**: Open-Meteo Historical Weather API
- **HTTP İstekleri**: Requests 2.31+
- **Görsel İşleme**: Pillow 10.0+
- **Python Versiyonu**: 3.11+

### Proje Yapısı
```
RainMemory/
├── .streamlit/
│   └── config.toml          # Streamlit tema ayarları
├── data/
│   └── rainmemory.db        # SQLite veritabanı (otomatik oluşturulur)
├── uploads/                  # Yüklenen fotoğraflar
├── app.py                    # Ana Streamlit uygulaması
├── database.py               # Veritabanı işlemleri
├── weather.py                # Hava durumu API entegrasyonu
├── config.py                 # Uygulama konfigürasyonu
├── seed_data.py              # Demo veri oluşturma
├── requirements.txt          # Python bağımlılıkları
├── README.md                 # Proje dokümantasyonu
├── KULLANIM_KILAVUZU.md      # Kullanıcı kılavuzu
└── PROJE_OZETI.md            # Bu dosya
```

## Özellikler

### 1. Olay Kayıt Sistemi
- ✅ Konum bazlı kayıt (İl, İlçe, Koordinat)
- ✅ Tarih ve saat bilgisi
- ✅ Yağış miktarı kaydı (mm)
- ✅ Ciddiyet seviyesi seçimi (4 kategori)
- ✅ Detaylı açıklama alanı
- ✅ Fotoğraf yükleme desteği
- ✅ Otomatik kayıt numarası oluşturma

### 2. Görselleştirme
- ✅ Interaktif Türkiye haritası
- ✅ Ciddiyet seviyesine göre renkli işaretler
- ✅ Popup ile detaylı bilgi görüntüleme
- ✅ Şehir bazlı istatistikler

### 3. Analiz ve Raporlama
- ✅ Tekrarlayan olay analizi
- ✅ Öncelik skorlama sistemi
- ✅ İl ve ilçe bazlı filtreleme
- ✅ Tarih bazlı sıralama
- ✅ CSV formatında veri dışa aktarma

### 4. Hava Durumu Entegrasyonu
- ✅ Open-Meteo API entegrasyonu
- ✅ Geçmiş yağış verisi sorgulama
- ✅ Koordinat bazlı günlük yağış tahmini

### 5. Kullanıcı Arayüzü
- ✅ Türkçe arayüz
- ✅ Responsive tasarım
- ✅ Lacivert-Açık Mavi-Beyaz belediye teması
- ✅ Modern ve profesyonel görünüm
- ✅ Kullanıcı dostu form yapısı

## Renk Paleti

Belediye yönetim paneli görünümü için özel olarak tasarlanmış renk şeması:

- **Lacivert (#1e3a5f)**: Ana renk, başlıklar, önemli butonlar
- **Açık Mavi (#4a90e2)**: İkincil renk, linkler, vurgular
- **Beyaz (#ffffff)**: Arka plan, kartlar
- **Yeşil (#28a745)**: Başarı mesajları
- **Turuncu (#f39c12)**: Uyarılar
- **Kırmızı (#c0392b)**: Kritik durumlar

## Veritabanı Şeması

### `flood_reports` Tablosu
```sql
CREATE TABLE flood_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    district TEXT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    event_date TEXT NOT NULL,
    rainfall_mm REAL,
    severity TEXT NOT NULL,
    description TEXT,
    image_path TEXT,
    image_review TEXT DEFAULT 'Bekliyor',
    created_at TEXT NOT NULL
);

CREATE INDEX idx_location_date 
ON flood_reports(latitude, longitude, event_date);
```

## API Kullanımı

### Open-Meteo Historical Weather API
```python
# Endpoint
https://archive-api.open-meteo.com/v1/archive

# Parametreler
{
    "latitude": float,
    "longitude": float,
    "start_date": "YYYY-MM-DD",
    "end_date": "YYYY-MM-DD",
    "daily": "precipitation_sum",
    "timezone": "auto"
}
```

## Kurulum ve Çalıştırma

### Hızlı Başlangıç
```powershell
# 1. Virtual environment oluştur
python -m venv .venv

# 2. Aktif et
.venv\Scripts\Activate.ps1

# 3. Bağımlılıkları yükle
pip install -r requirements.txt

# 4. Uygulamayı başlat
streamlit run app.py
```

Uygulama otomatik olarak `http://localhost:8501` adresinde açılır.

### Demo Veri Ekleme
```powershell
python seed_data.py
```

## Kullanım Senaryoları

### Senaryo 1: Vatandaş Bildirimi
1. Vatandaş taşkın gözlemler
2. Web arayüzünden konum ve detayları girer
3. İsteğe bağlı fotoğraf yükler
4. Sistem kaydı veritabanına kaydeder
5. Haritada olay işaretlenir

### Senaryo 2: Belediye Risk Analizi
1. Yönetici analiz sekmesini açar
2. Tekrarlayan olayları görüntüler
3. Yüksek öncelikli bölgeleri tespit eder
4. Altyapı iyileştirme kararı alır

### Senaryo 3: Tarihsel Yağış Sorgusu
1. Kullanıcı koordinat ve tarih girer
2. Sistem Open-Meteo API'yi sorgular
3. O güne ait yağış miktarını gösterir
4. Veri kaydedilen olayla karşılaştırılır

## Güvenlik ve Veri Yönetimi

### Veri Güvenliği
- ✅ SQLite veritabanı yerel saklanır
- ✅ SQL injection koruması (parameterized queries)
- ✅ Dosya yükleme validasyonu
- ✅ Güvenli dosya adı oluşturma

### Veri Doğrulama
- ✅ Zorunlu alan kontrolü (İl, Koordinat, Tarih)
- ✅ Veri tipi validasyonu
- ✅ Görsel format kontrolü (JPG, JPEG, PNG)

## Performans

### Optimizasyonlar
- Veritabanı indeksleme (konum + tarih)
- Pandas DataFrame kullanımı
- Lazy loading
- Efficient data filtering

### Kapasiteler
- Binlerce kayıt yönetimi
- Hızlı harita render
- Anlık filtreleme ve sıralama

## Gelecek Geliştirmeler (Roadmap)

### Faz 2: Gelişmiş Özellikler
- [ ] Kullanıcı yetkilendirme sistemi
- [ ] Fotoğraf AI doğrulama
- [ ] Gerçek zamanlı bildirim sistemi
- [ ] Email/SMS alert sistemi
- [ ] Mobil uygulama

### Faz 3: Tahmine Dayalı Özellikler
- [ ] Makine öğrenmesi risk tahmini
- [ ] Hava durumu tahmin entegrasyonu
- [ ] Erken uyarı sistemi
- [ ] Trend analizi ve raporlama

### Faz 4: Entegrasyonlar
- [ ] E-devlet entegrasyonu
- [ ] Meteoroloji Genel Müdürlüğü API
- [ ] AFAD bildirim sistemi
- [ ] GIS sistemleri entegrasyonu

## Sınırlamalar ve Uyarılar

⚠️ **Önemli Notlar:**
- Bu sistem bir MVP (Minimum Viable Product) prototipidir
- Resmi erken uyarı veya sel tahmini üretmez
- Open-Meteo verileri yeniden analiz verisidir, yerel ölçüm değildir
- Fotoğraf doğrulama henüz manuel yapılmalıdır
- Sistem karar destek amaçlıdır, tek başına eylem kaynağı değildir

## Lisans ve Kullanım

Bu sistem belediye yönetim amaçlı geliştirilmiştir. Ticari olmayan kamu hizmeti kullanımları için uygundur.

## İletişim ve Destek

Teknik destek, özellik talepleri veya hata bildirimi için sistem yöneticisi ile iletişime geçin.

---

**RainMemory MVP 1.0**  
*Şehrin Yağmur Hafızası · Taşkın Kayıt ve Karar Destek Sistemi*  
© 2025 - Belediye Yönetim Sistemleri
