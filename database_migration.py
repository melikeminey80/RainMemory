"""
RainMemory - Veritabanı Migration ve Yedekleme
Mevcut verileri koruyarak yeni tabloları ve sütunları ekler
"""
import sqlite3
from pathlib import Path
from datetime import datetime
import shutil

DB_PATH = Path(__file__).parent / "data" / "rainmemory.db"
BACKUP_DIR = Path(__file__).parent / "data" / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def backup_database():
    """
    SQLite Connection.backup() yöntemiyle tutarlı yedekleme yapar
    """
    if not DB_PATH.exists():
        print("❌ Veritabanı dosyası bulunamadı. Migration gereksiz.")
        return None
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"rainmemory_backup_{timestamp}.db"
    
    print(f"📦 Yedekleme başlatılıyor: {backup_path.name}")
    
    try:
        # Kaynak veritabanına bağlan
        source_conn = sqlite3.connect(DB_PATH)
        
        # Hedef yedek dosyasına bağlan
        backup_conn = sqlite3.connect(backup_path)
        
        # SQLite backup API kullan (tutarlı ve güvenli)
        source_conn.backup(backup_conn)
        
        # Bağlantıları kapat
        backup_conn.close()
        source_conn.close()
        
        print(f"✅ Yedekleme tamamlandı: {backup_path}")
        
        # Yedek dosyasını doğrula
        if not backup_path.exists():
            raise Exception("Yedek dosyası oluşturulamadı")
        
        # Yedek dosyasının açılabilir olduğunu test et
        test_conn = sqlite3.connect(backup_path)
        cursor = test_conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM flood_reports")
        count = cursor.fetchone()[0]
        test_conn.close()
        
        print(f"✅ Yedek doğrulandı: {count} kayıt bulundu")
        
        return backup_path
        
    except Exception as e:
        print(f"❌ Yedekleme hatası: {e}")
        if backup_path.exists():
            backup_path.unlink()  # Hatalı yedek dosyasını sil
        raise


def check_column_exists(cursor, table_name, column_name):
    """
    Tabloda sütunun var olup olmadığını kontrol eder
    """
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns


def check_table_exists(cursor, table_name):
    """
    Tablonun var olup olmadığını kontrol eder
    """
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=?
    """, (table_name,))
    return cursor.fetchone() is not None


def migrate_database():
    """
    Veritabanı migration işlemini güvenli şekilde gerçekleştirir
    Transaction içinde çalışır, hata durumunda rollback yapar
    """
    print("\n🔧 Migration başlatılıyor...")
    
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")  # Foreign key kontrolünü aktif et
    cursor = conn.cursor()
    
    try:
        # Migration'ları transaction içinde yap
        conn.execute("BEGIN TRANSACTION")
        
        # 1. FLOOD_REPORTS tablosuna yeni sütunlar ekle
        print("\n📝 flood_reports tablosu genişletiliyor...")
        
        new_columns = [
            ("status", "TEXT DEFAULT 'new'"),
            ("verified_at", "TEXT"),
            ("verified_by", "TEXT"),
            ("is_duplicate", "INTEGER DEFAULT 0"),
            ("parent_report_id", "INTEGER"),
            ("hotspot_id", "INTEGER"),
        ]
        
        for col_name, col_def in new_columns:
            if not check_column_exists(cursor, "flood_reports", col_name):
                cursor.execute(f"ALTER TABLE flood_reports ADD COLUMN {col_name} {col_def}")
                print(f"  ✅ Sütun eklendi: {col_name}")
            else:
                print(f"  ⏭️  Sütun zaten mevcut: {col_name}")
        
        # 2. HOTSPOT_ZONES tablosunu oluştur
        print("\n📝 hotspot_zones tablosu oluşturuluyor...")
        
        if not check_table_exists(cursor, "hotspot_zones"):
            cursor.execute("""
                CREATE TABLE hotspot_zones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    center_lat REAL NOT NULL,
                    center_lon REAL NOT NULL,
                    zone_name TEXT,
                    report_count INTEGER DEFAULT 0,
                    first_event_date TEXT,
                    last_event_date TEXT,
                    avg_severity REAL,
                    priority_score REAL,
                    status TEXT DEFAULT 'active',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            print("  ✅ Tablo oluşturuldu: hotspot_zones")
        else:
            print("  ⏭️  Tablo zaten mevcut: hotspot_zones")
        
        # 3. VERIFICATION_HISTORY tablosunu oluştur
        print("\n📝 verification_history tablosu oluşturuluyor...")
        
        if not check_table_exists(cursor, "verification_history"):
            cursor.execute("""
                CREATE TABLE verification_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    verified_by TEXT,
                    verification_note TEXT,
                    previous_status TEXT,
                    verified_at TEXT NOT NULL,
                    FOREIGN KEY (report_id) REFERENCES flood_reports(id) ON DELETE CASCADE
                )
            """)
            print("  ✅ Tablo oluşturuldu: verification_history")
        else:
            print("  ⏭️  Tablo zaten mevcut: verification_history")
        
        # 4. IMPROVEMENT_ACTIONS tablosunu oluştur
        print("\n📝 improvement_actions tablosu oluşturuluyor...")
        
        if not check_table_exists(cursor, "improvement_actions"):
            cursor.execute("""
                CREATE TABLE improvement_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotspot_id INTEGER,
                    location_name TEXT NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    action_type TEXT NOT NULL,
                    action_date TEXT NOT NULL,
                    description TEXT,
                    cost_estimate REAL,
                    before_event_count INTEGER,
                    after_event_count INTEGER,
                    success_rate REAL,
                    status TEXT DEFAULT 'planned',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (hotspot_id) REFERENCES hotspot_zones(id) ON DELETE SET NULL
                )
            """)
            print("  ✅ Tablo oluşturuldu: improvement_actions")
        else:
            print("  ⏭️  Tablo zaten mevcut: improvement_actions")
        
        # 5. İndeksler oluştur
        print("\n📝 İndeksler oluşturuluyor...")
        
        indexes = [
            ("idx_reports_status", "flood_reports", "status"),
            ("idx_reports_hotspot", "flood_reports", "hotspot_id"),
            ("idx_verification_report", "verification_history", "report_id"),
            ("idx_verification_status", "verification_history", "status"),
            ("idx_improvement_hotspot", "improvement_actions", "hotspot_id"),
            ("idx_improvement_status", "improvement_actions", "status"),
            ("idx_hotspot_status", "hotspot_zones", "status"),
        ]
        
        for idx_name, table, column in indexes:
            try:
                cursor.execute(f"""
                    CREATE INDEX IF NOT EXISTS {idx_name} 
                    ON {table}({column})
                """)
                print(f"  ✅ İndeks oluşturuldu: {idx_name}")
            except sqlite3.OperationalError as e:
                print(f"  ⚠️  İndeks zaten var veya hata: {idx_name}")
        
        # Transaction'ı commit et
        conn.commit()
        print("\n✅ Migration başarıyla tamamlandı!")
        
    except Exception as e:
        # Hata durumunda rollback yap
        conn.rollback()
        print(f"\n❌ Migration hatası! Rollback yapıldı: {e}")
        raise
    
    finally:
        conn.close()


def verify_migration():
    """
    Migration sonrası veri bütünlüğünü ve yapısal değişiklikleri doğrular
    """
    print("\n🔍 Migration doğrulaması başlatılıyor...\n")
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    verification_results = {
        "success": True,
        "errors": [],
        "warnings": [],
        "info": []
    }
    
    try:
        # 1. Tablo varlık kontrolü
        print("1️⃣ Tablo varlık kontrolü:")
        required_tables = [
            "flood_reports",
            "hotspot_zones", 
            "verification_history",
            "improvement_actions"
        ]
        
        for table in required_tables:
            exists = check_table_exists(cursor, table)
            if exists:
                print(f"  ✅ {table}")
                verification_results["info"].append(f"Tablo mevcut: {table}")
            else:
                print(f"  ❌ {table} - BULUNAMADI!")
                verification_results["errors"].append(f"Tablo bulunamadı: {table}")
                verification_results["success"] = False
        
        # 2. flood_reports yeni sütun kontrolü
        print("\n2️⃣ flood_reports yeni sütunlar:")
        new_columns = ["status", "verified_at", "verified_by", "is_duplicate", 
                      "parent_report_id", "hotspot_id"]
        
        for col in new_columns:
            exists = check_column_exists(cursor, "flood_reports", col)
            if exists:
                print(f"  ✅ {col}")
                verification_results["info"].append(f"Sütun mevcut: {col}")
            else:
                print(f"  ❌ {col} - BULUNAMADI!")
                verification_results["errors"].append(f"Sütun bulunamadı: {col}")
                verification_results["success"] = False
        
        # 3. Kayıt sayısı kontrolü
        print("\n3️⃣ Kayıt sayısı kontrolü:")
        cursor.execute("SELECT COUNT(*) FROM flood_reports")
        count = cursor.fetchone()[0]
        print(f"  📊 flood_reports: {count} kayıt")
        verification_results["info"].append(f"flood_reports: {count} kayıt")
        
        if count == 0:
            verification_results["warnings"].append("flood_reports tablosu boş!")
        
        # 4. ID bütünlüğü kontrolü
        print("\n4️⃣ ID bütünlüğü kontrolü:")
        cursor.execute("SELECT MIN(id), MAX(id), COUNT(DISTINCT id) FROM flood_reports")
        min_id, max_id, distinct_count = cursor.fetchone()
        print(f"  📊 ID aralığı: {min_id} - {max_id}")
        print(f"  📊 Benzersiz ID: {distinct_count}")
        
        if count != distinct_count:
            verification_results["errors"].append(
                f"ID tekrarı var! Toplam: {count}, Benzersiz: {distinct_count}"
            )
            verification_results["success"] = False
        
        # 5. Foreign key kontrolü
        print("\n5️⃣ Foreign key kontrolü:")
        cursor.execute("PRAGMA foreign_keys")
        fk_status = cursor.fetchone()[0]
        print(f"  🔗 Foreign keys: {'Aktif' if fk_status else 'Pasif'}")
        
        if not fk_status:
            verification_results["warnings"].append("Foreign key kontrolü pasif")
        
        # 6. İndeks kontrolü
        print("\n6️⃣ İndeks kontrolü:")
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='index' AND name LIKE 'idx_%'
            ORDER BY name
        """)
        indexes = cursor.fetchall()
        print(f"  📊 Toplam custom indeks: {len(indexes)}")
        for idx in indexes:
            print(f"    • {idx[0]}")
        
        # 7. Şema bilgisi
        print("\n7️⃣ Tablo şema özeti:")
        for table in required_tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            print(f"  📋 {table}: {len(columns)} sütun")
        
        print("\n" + "="*60)
        if verification_results["success"]:
            print("✅ TÜM DOĞRULAMA TESTLERİ BAŞARILI")
        else:
            print("❌ DOĞRULAMA BAŞARISIZ - HATALAR VAR!")
            for error in verification_results["errors"]:
                print(f"  ❌ {error}")
        
        if verification_results["warnings"]:
            print("\n⚠️  UYARILAR:")
            for warning in verification_results["warnings"]:
                print(f"  ⚠️  {warning}")
        
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Doğrulama hatası: {e}")
        verification_results["success"] = False
        verification_results["errors"].append(str(e))
    
    finally:
        conn.close()
    
    return verification_results


def run_migration():
    """
    Tam migration sürecini çalıştırır: yedekleme -> migration -> doğrulama
    """
    print("="*60)
    print("RAINMEMORY VERİTABANI MİGRATION")
    print("="*60)
    
    try:
        # 1. Yedekleme
        backup_path = backup_database()
        
        if backup_path is None:
            print("⚠️  Yedekleme yapılamadı, migration iptal edildi.")
            return False
        
        # 2. Migration
        migrate_database()
        
        # 3. Doğrulama
        verification_results = verify_migration()
        
        # 4. Sonuç
        if verification_results["success"]:
            print("\n🎉 FAZ 1 BAŞARIYLA TAMAMLANDI!")
            print(f"📦 Yedek dosyası: {backup_path}")
            return True
        else:
            print("\n❌ FAZ 1 BAŞARISIZ!")
            print(f"🔙 Yedekten geri dönmek için: {backup_path}")
            return False
            
    except Exception as e:
        print(f"\n❌ Kritik hata: {e}")
        print("🔙 Yedek dosyasından geri dönmeyi düşünün.")
        return False


if __name__ == "__main__":
    success = run_migration()
    exit(0 if success else 1)
