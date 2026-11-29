"""
Raporlar modülü doğrulama testleri
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.chdir(os.path.dirname(__file__))

def run_tests():
    errors = []
    
    # Test 1: Database ve veri
    try:
        from database import init_db, get_reports, get_dashboard_stats
        init_db()
        reports = get_reports()
        print(f"Test 1 - Veri yukleme: {len(reports)} kayit OK")
        print(f"  Sutunlar: {list(reports.columns)}")
    except Exception as e:
        errors.append(f"Test 1 FAIL: {e}")
        print(f"Test 1 FAIL: {e}")
        return

    # Test 2: Pandas islemleri
    try:
        import pandas as pd
        reports["event_date_dt"] = pd.to_datetime(reports["event_date"], errors="coerce")
        severity_priority_map = {
            "Su birikintisi": "Düşük",
            "Yolu etkileyen taşkın": "Orta",
            "Bina / iş yeri etkilenmiş": "Yüksek",
            "Can güvenliği riski bildirildi": "Yüksek"
        }
        reports["oncelik"] = reports["severity"].map(severity_priority_map).fillna("Bilinmiyor")
        print(f"Test 2 - Oncelik esleme: {reports['oncelik'].value_counts().to_dict()} OK")
    except Exception as e:
        errors.append(f"Test 2 FAIL: {e}")
        print(f"Test 2 FAIL: {e}")

    # Test 3: Filtreleme
    try:
        filtered = reports[reports["city"] == "Zonguldak"]
        print(f"Test 3 - Filtreleme (Zonguldak): {len(filtered)} kayit OK")
        filtered_all = reports.copy()
        print(f"Test 3b - Tum veri: {len(filtered_all)} kayit OK")
    except Exception as e:
        errors.append(f"Test 3 FAIL: {e}")
        print(f"Test 3 FAIL: {e}")

    # Test 4: CSV olusturma
    try:
        csv_data = "\ufeff" + reports[["id","city","district","severity","event_date","rainfall_mm"]].to_csv(index=False, encoding="utf-8")
        assert csv_data.startswith("\ufeff"), "BOM eksik!"
        print(f"Test 4 - CSV uretimi: {len(csv_data)} byte, BOM OK")
    except Exception as e:
        errors.append(f"Test 4 FAIL: {e}")
        print(f"Test 4 FAIL: {e}")

    # Test 5: fpdf2 import
    try:
        from fpdf import FPDF
        print("Test 5 - fpdf2 import OK")
    except ImportError as e:
        errors.append(f"Test 5 FAIL: fpdf2 not installed: {e}")
        print(f"Test 5 FAIL: {e}")
        return

    # Test 6: Font kontrolu
    try:
        font_path = None
        possible_fonts = [
            os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arial.ttf"),
            os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "segoeui.ttf"),
            os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "tahoma.ttf"),
        ]
        for fp in possible_fonts:
            if os.path.exists(fp):
                font_path = fp
                break
        if font_path is None:
            import fpdf
            fpdf_dir = os.path.dirname(fpdf.__file__)
            dejavu = os.path.join(fpdf_dir, "font", "DejaVuSans.ttf")
            if os.path.exists(dejavu):
                font_path = dejavu
        
        assert font_path is not None, "Font bulunamadi!"
        print(f"Test 6 - Font: {os.path.basename(font_path)} OK")
    except Exception as e:
        errors.append(f"Test 6 FAIL: {e}")
        print(f"Test 6 FAIL: {e}")
        return

    # Test 7: PDF olusturma ve Turkce karakter
    try:
        pdf = FPDF()
        pdf.add_font("DejaVu", "", font_path, uni=True)
        pdf.add_font("DejaVu", "B", font_path, uni=True)
        pdf.add_page()
        pdf.set_font("DejaVu", "B", 14)
        pdf.cell(0, 10, "RainMemory Test Raporu", new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.set_font("DejaVu", "", 10)
        
        # Turkce karakter testi
        test_chars = "Türkçe: çÇğĞıİöÖşŞüÜ"
        pdf.cell(0, 7, test_chars, new_x="LMARGIN", new_y="NEXT")
        
        for _, row in reports.head(3).iterrows():
            line = f"{row['city']} / {row['district']} - {row['severity']}"
            pdf.cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
        
        pdf_bytes = pdf.output()
        assert len(pdf_bytes) > 100, "PDF cok kisa!"
        print(f"Test 7 - PDF uretimi: {len(pdf_bytes)} byte OK")
        
        # PDF dosyaya yaz ve kontrol et
        test_pdf_path = os.path.join(os.path.dirname(__file__), "test_output.pdf")
        with open(test_pdf_path, "wb") as f:
            f.write(bytes(pdf_bytes))
        assert os.path.exists(test_pdf_path), "PDF dosya olusturulamadi!"
        file_size = os.path.getsize(test_pdf_path)
        print(f"  PDF dosya boyutu: {file_size} byte")
        os.remove(test_pdf_path)
        print("  Test PDF silindi OK")
    except Exception as e:
        errors.append(f"Test 7 FAIL: {e}")
        print(f"Test 7 FAIL: {e}")

    # Test 8: Zaman serisi analizi
    try:
        import pandas as pd
        daily = reports.dropna(subset=["event_date_dt"]).set_index("event_date_dt").resample("D").size()
        print(f"Test 8 - Zaman serisi: {len(daily)} gun OK")
    except Exception as e:
        errors.append(f"Test 8 FAIL: {e}")
        print(f"Test 8 FAIL: {e}")

    # Test 9: Plotly import
    try:
        import plotly.graph_objects as go
        import plotly.express as px
        print("Test 9 - Plotly import OK")
    except Exception as e:
        errors.append(f"Test 9 FAIL: {e}")
        print(f"Test 9 FAIL: {e}")

    # Test 10: Bos veri senaryosu
    try:
        import pandas as pd
        empty_df = pd.DataFrame()
        assert empty_df.empty, "Bos DataFrame testi basarisiz!"
        print(f"Test 10 - Bos DataFrame kontrolu OK")
    except Exception as e:
        errors.append(f"Test 10 FAIL: {e}")
        print(f"Test 10 FAIL: {e}")

    # Test 11: Diger modullerin calismasi
    try:
        stats = get_dashboard_stats()
        assert "total_reports" in stats, "Dashboard stats eksik!"
        print(f"Test 11 - Dashboard stats: total={stats['total_reports']} OK")
    except Exception as e:
        errors.append(f"Test 11 FAIL: {e}")
        print(f"Test 11 FAIL: {e}")

    # Sonuc
    print()
    if errors:
        print(f"=== {len(errors)} TEST BASARISIZ ===")
        for e in errors:
            print(f"  X {e}")
    else:
        print("=== TUM TESTLER BASARILI ===")

if __name__ == "__main__":
    run_tests()
