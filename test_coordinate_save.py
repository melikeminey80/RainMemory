"""
Koordinat kaydetme testleri
"""
from database import add_report, get_reports
from datetime import date

print("🧪 Koordinat kaydetme testi başlatılıyor...\n")

# Test koordinatları
test_data = {
    "city": "Test Şehir",
    "district": "Test İlçe",
    "latitude": 40.1234,
    "longitude": 29.5678,
    "event_date": date.today().isoformat(),
    "rainfall_mm": 50.0,
    "severity": "Su birikintisi",
    "description": "Koordinat kayıt testi",
    "image_path": None,
    "image_review": "Test"
}

print("📝 Test kaydı oluşturuluyor...")
print(f"   Koordinatlar: {test_data['latitude']}, {test_data['longitude']}")

# Kaydet
report_id = add_report(test_data)
print(f"✅ Kayıt oluşturuldu. ID: {report_id}\n")

# Geri oku
print("📖 Kayıt kontrol ediliyor...")
reports = get_reports()
test_report = reports[reports['id'] == report_id].iloc[0]

print(f"   ID: {test_report['id']}")
print(f"   Şehir: {test_report['city']}")
print(f"   Enlem: {test_report['latitude']}")
print(f"   Boylam: {test_report['longitude']}")

# Doğrula
if (test_report['latitude'] == test_data['latitude'] and 
    test_report['longitude'] == test_data['longitude']):
    print("\n✅ BAŞARILI: Koordinatlar doğru şekilde kaydedildi!")
else:
    print(f"\n❌ HATA: Koordinatlar eşleşmiyor!")
    print(f"   Beklenen: {test_data['latitude']}, {test_data['longitude']}")
    print(f"   Kaydedilen: {test_report['latitude']}, {test_report['longitude']}")

print(f"\n📊 Toplam kayıt sayısı: {len(reports)}")
