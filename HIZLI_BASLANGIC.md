# 🚀 RainMemory - Hızlı Başlangıç

## 3 Adımda Başlayın

### 1️⃣ Kurulum

```powershell
# Virtual environment oluştur ve aktif et
python -m venv .venv
.venv\Scripts\Activate.ps1

# Bağımlılıkları yükle
pip install -r requirements.txt
```

**Not:** Eğer PowerShell aktivasyon hatası alırsanız:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### 2️⃣ Demo Veriler (Opsiyonel)

```powershell
python seed_data.py
```

8 örnek taşkın kaydı ekler: Zonguldak, İstanbul, Ankara, İzmir, Trabzon, Rize

### 3️⃣ Uygulamayı Başlat

```powershell
streamlit run app.py
```

Tarayıcınızda otomatik olarak açılır: `http://localhost:8501`

---

## ✨ Ne Yapabilirsiniz?

### 📍 Yeni Olay Kaydet
1. "Yeni Olay Kaydı" sekmesine gidin
2. İl, koordinat, tarih bilgilerini girin
3. Yağış miktarı ve etki seviyesini seçin
4. İsteğe bağlı fotoğraf yükleyin
5. "✅ Kaydı Oluştur" butonuna tıklayın

### 🗺️ Haritayı İnceleyin
1. "Taşkın Haritası" sekmesine gidin
2. Türkiye haritasında tüm olayları görün
3. İşaretlere tıklayarak detayları okuyun
4. Renk kodlarına dikkat edin (ciddiyet seviyesi)

### 📊 Analiz Yapın
1. "Analiz ve Raporlar" sekmesine gidin
2. Tekrarlayan olayları görün
3. İl/ilçe bazlı filtreleyin
4. CSV formatında indirin

### 🌦️ Geçmiş Yağış Sorgula
1. "Yeni Olay Kaydı" sekmesinin altına inin
2. Koordinat ve tarih girin
3. "🔍 Sorgula" butonuna tıklayın
4. Tarihsel yağış verisini görün

---

## 🎨 Arayüz Renkleri

- **Mavi işaretler**: Su birikintisi
- **Turuncu işaretler**: Yolu etkileyen taşkın
- **Koyu turuncu**: Bina/iş yeri etkilenmiş
- **Kırmızı işaretler**: Can güvenliği riski

---

## 📦 Dosya Yapısı

```
RainMemory/
├── app.py              # Ana uygulama
├── database.py         # Veritabanı işlemleri
├── weather.py          # Yağış API
├── seed_data.py        # Demo veriler
├── data/
│   └── rainmemory.db  # SQLite veritabanı
└── uploads/           # Yüklenen fotoğraflar
```

---

## ⚡ Hızlı Komutlar

```powershell
# Uygulamayı başlat
.venv\Scripts\Activate.ps1
streamlit run app.py

# Demo veri ekle
python seed_data.py

# Veritabanı durumunu kontrol et
python -c "from database import get_reports; print(f'{len(get_reports())} kayıt var')"
```

---

## 🆘 Sorun mu Yaşıyorsunuz?

### Uygulama açılmıyor
```powershell
# Virtual environment aktif mi kontrol edin
.venv\Scripts\Activate.ps1

# Paketler yüklü mü kontrol edin
pip list
```

### Port 8501 kullanımda
```powershell
# Farklı port kullanın
streamlit run app.py --server.port 8502
```

### Veritabanı hatası
```powershell
# Veritabanını yeniden oluştur
Remove-Item data\rainmemory.db
python -c "from database import init_db; init_db()"
```

---

## 📚 Daha Fazla Bilgi

- **Detaylı kullanım**: `KULLANIM_KILAVUZU.md`
- **Teknik detaylar**: `PROJE_OZETI.md`
- **Proje bilgileri**: `README.md`

---

**🌧️ RainMemory** · Şehrin Yağmur Hafızası  
*MVP 1.0* · Kolay, Hızlı, Etkili
