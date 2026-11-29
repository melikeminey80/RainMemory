# RainMemory MVP

Türkiye'deki yağış kaynaklı taşkın ve su birikintisi kayıtlarını konum, tarih ve yağış bilgisiyle saklayan Streamlit prototipi.

## Gereksinimler
- Python 3.11+
- İnternet bağlantısı (Open-Meteo geçmiş yağış sorgusu için)

## Windows PowerShell kurulumu
```powershell
cd RainMemory
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

PowerShell aktivasyon izni hatası verirse, aynı terminal oturumunda şu komut kullanılabilir:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## macOS / Linux
```bash
cd RainMemory
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## İlk modül neler yapıyor?
- Olay kaydı ekler (il, ilçe, koordinat, tarih, yağış, etki, açıklama, fotoğraf).
- Kayıtları SQLite veritabanında saklar.
- Kayıtları haritada gösterir.
- Aynı il/ilçedeki tekrar kayıtlarını özetler.
- Open-Meteo Historical Weather API üzerinden geçmiş günlük yağış toplamını sorgular.
- CSV dışa aktarımı sağlar.

## Veritabanı
İlk çalıştırmada `data/rainmemory.db` otomatik oluşturulur. `flood_reports` tablosu olay kayıtlarını saklar.

## Önemli veri notları
- Open-Meteo geçmiş hava durumu verisi yeniden analiz/model verisidir; yerel yağış ölçerinin birebir ölçümü değildir.
- Demo için girilen sentetik kayıtlar gerçek olay gibi sunulmamalıdır.
- Bu MVP taşkın tahmini, resmî erken uyarı veya mühendislik teşhisi üretmez.
- Fotoğraf sınıflandırma/AI doğrulama henüz bu ilk modüle bağlanmamıştır. İlk aşamada fotoğraf ve kullanıcı bildirimi kaydedilir; sonraki modülde hazır model entegrasyonu yapılacaktır.
