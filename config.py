"""
RainMemory - Konfigürasyon Ayarları
"""

# Uygulama Ayarları
APP_TITLE = "RainMemory | Şehrin Yağmur Hafızası"
APP_ICON = "🌧️"
APP_VERSION = "MVP 1.0"

# Renk Paleti - Belediye Teması
COLORS = {
    "primary": "#1e3a5f",      # Lacivert
    "secondary": "#4a90e2",    # Açık Mavi
    "accent": "#ffffff",       # Beyaz
    "success": "#28a745",      # Yeşil
    "warning": "#f39c12",      # Turuncu
    "danger": "#c0392b",       # Kırmızı
    "info": "#17a2b8"          # Turkuaz
}

# Harita Ayarları
MAP_DEFAULT_CENTER = [39.0, 35.0]  # Türkiye merkezi
MAP_DEFAULT_ZOOM = 6

# Ciddiyet Renk Haritası
SEVERITY_COLORS = {
    "Su birikintisi": COLORS["secondary"],
    "Yolu etkileyen taşkın": COLORS["warning"],
    "Bina / iş yeri etkilenmiş": "#e67e22",
    "Can güvenliği riski bildirildi": COLORS["danger"]
}

# Öncelik Etiketleri
PRIORITY_LABELS = {
    "high": "🔴 Yüksek",
    "medium": "🟡 Orta",
    "low": "🟢 Takip"
}

# Veritabanı
DB_NAME = "rainmemory.db"

# Dosya Yükleme
ALLOWED_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png"]
MAX_IMAGE_SIZE_MB = 10
