# 🌧️ RainMemory - Kullanım Kılavuzu

## Sistemin Amacı

RainMemory, şehirlerdeki yağış kaynaklı taşkın ve su birikintisi olaylarını kaydetmek, haritalandırmak ve analiz etmek için geliştirilmiş bir belediye yönetim panelidir.

## Kurulum

### 1. Gereksinimler
- Python 3.11 veya üzeri
- İnternet bağlantısı (tarihi yağış verileri için)

### 2. Kurulum Adımları (Windows)

```powershell
# Proje klasörüne gidin
cd RainMemory

# Virtual environment oluşturun
python -m venv .venv

# Virtual environment'ı aktif edin
.venv\Scripts\Activate.ps1

# Eğer ExecutionPolicy hatası alırsanız:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1

# Pip'i güncelleyin
python -m pip install --upgrade pip

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# Uygulamayı başlatın
streamlit run app.py
```

### 3. Demo Veriler (İsteğe Bağlı)

Demo verilerle test etmek için:

```powershell
.venv\Scripts\Activate.ps1
python seed_data.py
```

## Kullanım

### Uygulamayı Başlatma

```powershell
.venv\Scripts\Activate.ps1
streamlit run app.py
```

Tarayıcınızda otomatik olarak `http://localhost:8501` adresi açılacaktır.

### Ana Özellikler

#### 1. 📊 Sistem Özeti
Ana sayfada aşağıdaki metrikleri görebilirsiniz:
- **Toplam Olay Kaydı**: Sistemde kayıtlı toplam olay sayısı
- **Tekrarlı Bölge**: Birden fazla kez taşkın yaşanan bölge sayısı
- **Kayıtlı Şehir**: Kayıt bulunan şehir sayısı
- **Ortalama Yağış**: Tüm kayıtların ortalama yağış miktarı

#### 2. 📍 Yeni Olay Kaydı
Yeni bir taşkın veya su birikintisi olayı kaydetmek için:

**Konum Bilgileri:**
- İl (zorunlu)
- İlçe/Mahalle
- Enlem ve Boylam koordinatları

**Olay Detayları:**
- Olay tarihi
- Yağış miktarı (mm) - biliniyorsa
- Gözlenen etki seviyesi:
  - Su birikintisi
  - Yolu etkileyen taşkın
  - Bina/iş yeri etkilenmiş
  - Can güvenliği riski bildirildi
- Olay fotoğrafı (opsiyonel)

**Olay Açıklaması:**
- Detaylı açıklama alanı

Formu doldurduktan sonra **"✅ Kaydı Oluştur"** butonuna tıklayın.

**Geçmiş Yağış Verisi Sorgulama:**
- Bu bölümde Open-Meteo API kullanılarak tarihsel yağış verileri sorgulanabilir
- Enlem, boylam ve tarih bilgilerini girin
- **"🔍 Sorgula"** butonuna tıklayın
- Sistem o tarih için tahmini günlük yağış miktarını gösterecektir

#### 3. 🗺️ Taşkın Haritası
- Tüm kayıtlar Türkiye haritası üzerinde işaretlenir
- Her işaretin rengi olay ciddiyetine göre değişir:
  - 🔵 Mavi: Su birikintisi
  - 🟠 Turuncu: Yolu etkileyen taşkın
  - 🟠 Koyu Turuncu: Bina/iş yeri etkilenmiş
  - 🔴 Kırmızı: Can güvenliği riski

- İşaretlere tıkladığınızda olay detaylarını görebilirsiniz
- Sağ panelde şehir bazlı dağılım bilgileri görüntülenir

#### 4. 📊 Analiz ve Raporlar

**Tekrarlayan Olaylar:**
- İl ve ilçe bazında tekrarlayan olaylar listelenir
- İnceleme önceliği otomatik hesaplanır:
  - 🔴 Yüksek: 3 veya daha fazla olay
  - 🟡 Orta: 2 olay
  - 🟢 Takip: 1 olay

**Tüm Kayıtlar:**
- Filtreleme seçenekleri:
  - İl bazlı filtreleme
  - Etki seviyesi filtreleme
  - Tarih sıralaması (yeni→eski veya eski→yeni)

- Kayıtları CSV formatında indirme

## Teknik Bilgiler

### Veritabanı
- SQLite veritabanı kullanılır
- Dosya konumu: `data/rainmemory.db`
- Otomatik oluşturulur

### Yağış Verileri
- Open-Meteo Historical Weather API kullanılır
- Veri yeniden analiz/model verisidir
- Yerel ölçüm istasyonunun kesin ölçümü değildir

### Fotoğraf Yükleme
- Desteklenen formatlar: JPG, JPEG, PNG
- Fotoğraflar `uploads/` klasörüne kaydedilir

## Önemli Notlar

⚠️ **Uyarılar:**
- Bu sistem bir karar destek prototipidir
- Resmi erken uyarı veya sel tahmini üretmez
- Veriler kullanıcı bildirimi veya demo olabilir
- Her kaydın kaynağı ve doğrulama durumu ayrıca tutulmalıdır
- Gerçek taşkın riski için detaylı saha çalışması gereklidir

## Destek

Herhangi bir sorun veya öneriniz için sistem yöneticisi ile iletişime geçin.

---

**RainMemory MVP 1.0** · Şehrin Yağmur Hafızası
