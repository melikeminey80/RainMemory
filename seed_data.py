"""
Demo veriler - Test için örnek taşkın kayıtları
"""
from datetime import date, timedelta
from database import init_db, add_report

def seed_demo_data():
    """Demo taşkın kayıtları ekler"""
    init_db()
    
    demo_reports = [
        {
            "city": "Zonguldak",
            "district": "Devrek",
            "latitude": 41.2194,
            "longitude": 31.9550,
            "event_date": (date.today() - timedelta(days=10)).isoformat(),
            "rainfall_mm": 65.5,
            "severity": "Yolu etkileyen taşkın",
            "description": "Ana cadde üzerinde su birikintisi ve trafik aksaması gözlendi.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "Zonguldak",
            "district": "Merkez",
            "latitude": 41.4564,
            "longitude": 31.7987,
            "event_date": (date.today() - timedelta(days=5)).isoformat(),
            "rainfall_mm": 42.3,
            "severity": "Su birikintisi",
            "description": "Şehir merkezinde dere yatağı taşma riski oluştu.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "İstanbul",
            "district": "Kartal",
            "latitude": 40.8986,
            "longitude": 29.1869,
            "event_date": (date.today() - timedelta(days=3)).isoformat(),
            "rainfall_mm": 89.2,
            "severity": "Bina / iş yeri etkilenmiş",
            "description": "Altyapı sorunu nedeniyle zemin kat dükkanlar su altında kaldı.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "Ankara",
            "district": "Çankaya",
            "latitude": 39.9208,
            "longitude": 32.8541,
            "event_date": (date.today() - timedelta(days=15)).isoformat(),
            "rainfall_mm": 35.7,
            "severity": "Su birikintisi",
            "description": "Yoğun yağış sonrası alt geçitte su birikintisi oluştu.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "İzmir",
            "district": "Bornova",
            "latitude": 38.4631,
            "longitude": 27.2136,
            "event_date": (date.today() - timedelta(days=7)).isoformat(),
            "rainfall_mm": 71.5,
            "severity": "Yolu etkileyen taşkın",
            "description": "Dere yatağında taşma, ana yolda araç trafiği durduruldu.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "Zonguldak",
            "district": "Devrek",
            "latitude": 41.2200,
            "longitude": 31.9560,
            "event_date": (date.today() - timedelta(days=2)).isoformat(),
            "rainfall_mm": 52.8,
            "severity": "Yolu etkileyen taşkın",
            "description": "Tekrarlayan taşkın, aynı bölgede ikinci kez su baskını.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "Trabzon",
            "district": "Ortahisar",
            "latitude": 41.0082,
            "longitude": 39.7278,
            "event_date": (date.today() - timedelta(days=12)).isoformat(),
            "rainfall_mm": 95.3,
            "severity": "Can güvenliği riski bildirildi",
            "description": "Heyelan riski nedeniyle bölge tahliye edildi.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        },
        {
            "city": "Rize",
            "district": "Merkez",
            "latitude": 41.0201,
            "longitude": 40.5234,
            "event_date": (date.today() - timedelta(days=8)).isoformat(),
            "rainfall_mm": 112.4,
            "severity": "Bina / iş yeri etkilenmiş",
            "description": "Dere taşkını sonucu 5 ev hasar gördü.",
            "image_path": None,
            "image_review": "Fotoğraf yok"
        }
    ]
    
    print("Demo veriler ekleniyor...")
    for i, report in enumerate(demo_reports, 1):
        report_id = add_report(report)
        print(f"{i}. Kayıt eklendi - ID: {report_id} | {report['city']} / {report['district']}")
    
    print(f"\nToplam {len(demo_reports)} demo kayıt başarıyla eklendi!")

if __name__ == "__main__":
    seed_demo_data()
