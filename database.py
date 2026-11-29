import sqlite3
from pathlib import Path
from datetime import datetime
import pandas as pd

DB_PATH = Path(__file__).parent / "data" / "rainmemory.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # Foreign key kontrolünü aktif et
    return conn


def init_db():
    """Tüm RainMemory tablolarını oluşturur ve eski veritabanlarını günceller."""
    with connect() as conn:
        # Ana bildirim tablosu
        conn.execute("""
            CREATE TABLE IF NOT EXISTS flood_reports (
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
                status TEXT DEFAULT 'new',
                verified_at TEXT,
                verified_by TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # Önceden oluşturulmuş flood_reports tablolarına eksik sütunları ekle.
        existing_columns = {
            row["name"] for row in
            conn.execute("PRAGMA table_info(flood_reports)").fetchall()
        }
        migrations = {
            "status": "TEXT DEFAULT 'new'",
            "verified_at": "TEXT",
            "verified_by": "TEXT",
        }
        for column, definition in migrations.items():
            if column not in existing_columns:
                conn.execute(
                    f"ALTER TABLE flood_reports ADD COLUMN {column} {definition}"
                )

        # Öncelikli / yoğun yağış bölgeleri
        conn.execute("""
            CREATE TABLE IF NOT EXISTS hotspot_zones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                center_lat REAL NOT NULL,
                center_lon REAL NOT NULL,
                zone_name TEXT,
                report_count INTEGER DEFAULT 0,
                first_event_date TEXT,
                last_event_date TEXT,
                avg_severity TEXT,
                priority_score REAL DEFAULT 0,
                status TEXT DEFAULT 'active',
                created_at TEXT,
                updated_at TEXT
            )
        """)

        # Bildirim doğrulama geçmişi
        conn.execute("""
            CREATE TABLE IF NOT EXISTS verification_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                verified_by TEXT,
                verification_note TEXT,
                previous_status TEXT,
                verified_at TEXT NOT NULL,
                FOREIGN KEY (report_id) REFERENCES flood_reports(id)
            )
        """)

        # Altyapı / iyileştirme faaliyetleri
        conn.execute("""
            CREATE TABLE IF NOT EXISTS improvement_actions (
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
                created_at TEXT,
                updated_at TEXT,
                FOREIGN KEY (hotspot_id) REFERENCES hotspot_zones(id)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_location_date
            ON flood_reports(latitude, longitude, event_date)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_verification_report
            ON verification_history(report_id, verified_at)
        """)

def add_report(report):
    with connect() as conn:
        cur = conn.execute("""
            INSERT INTO flood_reports
            (city, district, latitude, longitude, event_date, rainfall_mm,
             severity, description, image_path, image_review, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            report["city"], report["district"], report["latitude"], report["longitude"],
            report["event_date"], report["rainfall_mm"], report["severity"],
            report["description"], report["image_path"], report.get("image_review", "Bekliyor"),
            datetime.now().isoformat(timespec="seconds")
        ))
        return cur.lastrowid


def get_reports():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM flood_reports ORDER BY event_date DESC, id DESC").fetchall()
    import pandas as pd
    return pd.DataFrame([dict(row) for row in rows])


def count_reports():
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM flood_reports").fetchone()[0]


# ==================== YENİ FONKSİYONLAR ====================

def get_hotspots():
    """Hotspot bölgelerini getirir"""
    with connect() as conn:
        rows = conn.execute("""
            SELECT * FROM hotspot_zones 
            WHERE status = 'active'
            ORDER BY priority_score DESC, report_count DESC
        """).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def add_hotspot(hotspot_data):
    """Yeni hotspot bölgesi ekler"""
    with connect() as conn:
        cur = conn.execute("""
            INSERT INTO hotspot_zones
            (center_lat, center_lon, zone_name, report_count, 
             first_event_date, last_event_date, avg_severity, 
             priority_score, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            hotspot_data["center_lat"], hotspot_data["center_lon"],
            hotspot_data.get("zone_name"), hotspot_data.get("report_count", 0),
            hotspot_data.get("first_event_date"), hotspot_data.get("last_event_date"),
            hotspot_data.get("avg_severity"), hotspot_data.get("priority_score"),
            hotspot_data.get("status", "active"),
            datetime.now().isoformat(timespec="seconds"),
            datetime.now().isoformat(timespec="seconds")
        ))
        return cur.lastrowid


def update_hotspot(hotspot_id, updates):
    """Hotspot bilgilerini günceller"""
    updates["updated_at"] = datetime.now().isoformat(timespec="seconds")
    
    set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
    values = list(updates.values()) + [hotspot_id]
    
    with connect() as conn:
        conn.execute(f"""
            UPDATE hotspot_zones 
            SET {set_clause}
            WHERE id = ?
        """, values)


def get_verification_history(report_id=None):
    """Doğrulama geçmişini getirir"""
    with connect() as conn:
        if report_id:
            rows = conn.execute("""
                SELECT * FROM verification_history 
                WHERE report_id = ?
                ORDER BY verified_at DESC
            """, (report_id,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT vh.*, fr.city, fr.district
                FROM verification_history vh
                LEFT JOIN flood_reports fr ON vh.report_id = fr.id
                ORDER BY vh.verified_at DESC
            """).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def add_verification(verification_data):
    """Yeni doğrulama kaydı ekler"""
    with connect() as conn:
        # Önce önceki durumu al
        previous = conn.execute(
            "SELECT status FROM flood_reports WHERE id = ?",
            (verification_data["report_id"],)
        ).fetchone()
        
        previous_status = previous["status"] if previous else None
        
        # Doğrulama kaydı ekle
        cur = conn.execute("""
            INSERT INTO verification_history
            (report_id, status, verified_by, verification_note, 
             previous_status, verified_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            verification_data["report_id"],
            verification_data["status"],
            verification_data.get("verified_by"),
            verification_data.get("verification_note"),
            previous_status,
            datetime.now().isoformat(timespec="seconds")
        ))
        
        # flood_reports tablosunu güncelle
        conn.execute("""
            UPDATE flood_reports
            SET status = ?, verified_at = ?, verified_by = ?
            WHERE id = ?
        """, (
            verification_data["status"],
            datetime.now().isoformat(timespec="seconds"),
            verification_data.get("verified_by"),
            verification_data["report_id"]
        ))
        
        return cur.lastrowid


def update_report_status(report_id, status, verified_by=None, note=None):
    """Bildirim durumunu günceller ve doğrulama kaydı ekler"""
    verification_data = {
        "report_id": report_id,
        "status": status,
        "verified_by": verified_by,
        "verification_note": note
    }
    return add_verification(verification_data)


def get_improvement_actions(hotspot_id=None, status=None):
    """İyileştirme çalışmalarını getirir"""
    with connect() as conn:
        query = "SELECT * FROM improvement_actions WHERE 1=1"
        params = []
        
        if hotspot_id:
            query += " AND hotspot_id = ?"
            params.append(hotspot_id)
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        query += " ORDER BY action_date DESC"
        
        rows = conn.execute(query, params).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def add_improvement_action(action_data):
    """Yeni iyileştirme çalışması ekler"""
    with connect() as conn:
        cur = conn.execute("""
            INSERT INTO improvement_actions
            (hotspot_id, location_name, latitude, longitude, action_type,
             action_date, description, cost_estimate, before_event_count,
             after_event_count, success_rate, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            action_data.get("hotspot_id"),
            action_data["location_name"],
            action_data["latitude"],
            action_data["longitude"],
            action_data["action_type"],
            action_data["action_date"],
            action_data.get("description"),
            action_data.get("cost_estimate"),
            action_data.get("before_event_count"),
            action_data.get("after_event_count"),
            action_data.get("success_rate"),
            action_data.get("status", "planned"),
            datetime.now().isoformat(timespec="seconds"),
            datetime.now().isoformat(timespec="seconds")
        ))
        return cur.lastrowid


def update_improvement_action(action_id, updates):
    """İyileştirme çalışması bilgilerini günceller"""
    updates["updated_at"] = datetime.now().isoformat(timespec="seconds")
    
    set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
    values = list(updates.values()) + [action_id]
    
    with connect() as conn:
        conn.execute(f"""
            UPDATE improvement_actions 
            SET {set_clause}
            WHERE id = ?
        """, values)


def get_reports_by_status(status=None):
    """Durum bazlı raporları getirir"""
    with connect() as conn:
        if status:
            rows = conn.execute("""
                SELECT * FROM flood_reports 
                WHERE status = ?
                ORDER BY event_date DESC, id DESC
            """, (status,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM flood_reports 
                ORDER BY event_date DESC, id DESC
            """).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def get_dashboard_stats():
    """Dashboard için özet istatistikler"""
    with connect() as conn:
        stats = {}
        
        # Toplam bildirim
        stats["total_reports"] = conn.execute(
            "SELECT COUNT(*) FROM flood_reports"
        ).fetchone()[0]
        
        # Durum bazlı sayılar
        stats["new_reports"] = conn.execute(
            "SELECT COUNT(*) FROM flood_reports WHERE status = 'new'"
        ).fetchone()[0]
        
        stats["verified_reports"] = conn.execute(
            "SELECT COUNT(*) FROM flood_reports WHERE status = 'verified'"
        ).fetchone()[0]
        
        stats["pending_reports"] = conn.execute(
            "SELECT COUNT(*) FROM flood_reports WHERE status IN ('new', 'reviewing')"
        ).fetchone()[0]
        
        # Hotspot sayısı
        stats["active_hotspots"] = conn.execute(
            "SELECT COUNT(*) FROM hotspot_zones WHERE status = 'active'"
        ).fetchone()[0]
        
        stats["high_priority_hotspots"] = conn.execute(
            "SELECT COUNT(*) FROM hotspot_zones WHERE priority_score >= 70 AND status = 'active'"
        ).fetchone()[0]
        
        # İyileştirme çalışmaları
        stats["completed_improvements"] = conn.execute(
            "SELECT COUNT(*) FROM improvement_actions WHERE status = 'completed'"
        ).fetchone()[0]
        
        stats["planned_improvements"] = conn.execute(
            "SELECT COUNT(*) FROM improvement_actions WHERE status = 'planned'"
        ).fetchone()[0]
        
    return stats
