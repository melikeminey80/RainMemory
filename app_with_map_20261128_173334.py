from datetime import date
from pathlib import Path
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

from database import init_db, add_report, get_reports
from weather import historical_rainfall
from geocoding import reverse_geocode, geocode_address, TURKEY_CITIES

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="RainMemory | Şehrin Yağmur Hafızası", page_icon="🌧️", layout="wide")
init_db()

st.title("🌧️ RainMemory")
st.caption("Şehrin Yağmur Hafızası · Taşkın Kayıt ve Analiz Sistemi")

st.info("⚠️ Bu sistem bir kayıt ve karar-destek prototipidir. Resmî erken uyarı veya doğrulanmış sel tahmini üretmez.")

reports = get_reports()

# Özet metrikler - Profesyonel dashboard görünümü
st.markdown("### 📊 Sistem Özeti")
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric("📝 Toplam Olay Kaydı", len(reports))

with c2:
    if not reports.empty:
        repeated = reports.groupby(["city", "district"], dropna=False).size()
        st.metric("⚠️ Tekrarlı Bölge", int((repeated >= 2).sum()))
    else:
        st.metric("⚠️ Tekrarlı Bölge", 0)

with c3:
    if not reports.empty:
        st.metric("🏙️ Kayıtlı Şehir", int(reports["city"].nunique()))
    else:
        st.metric("🏙️ Kayıtlı Şehir", 0)

with c4:
    if not reports.empty and reports["rainfall_mm"].notna().any():
        avg_rain = reports["rainfall_mm"].mean()
        st.metric("🌧️ Ortalama Yağış", f"{avg_rain:.1f} mm")
    else:
        st.metric("🌧️ Ortalama Yağış", "— mm")

st.divider()
tab1, tab2, tab3 = st.tabs(["📍 Yeni Olay Kaydı", "🗺️ Taşkın Haritası", "📊 Analiz ve Raporlar"])

with tab1:
    st.markdown("### 📝 Yeni Taşkın / Su Birikintisi Kaydı")
    
    # Konum seçim bölümü
    st.markdown("#### 🌍 Konum Seçimi")
    st.caption("Olay yerini haritadan seçin, şehir adı ile arayın veya GPS ile konumunuzu kullanın.")
    
    # Session state'de koordinatları tut
    if 'selected_lat' not in st.session_state:
        st.session_state.selected_lat = 39.0
        st.session_state.selected_lon = 35.0
    if 'selected_city' not in st.session_state:
        st.session_state.selected_city = ""
    if 'selected_district' not in st.session_state:
        st.session_state.selected_district = ""
    
    # GPS Konumumu Bul butonu (üstte, belirgin)
    col_gps1, col_gps2, col_gps3 = st.columns([1, 2, 1])
    with col_gps2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; margin-bottom: 1rem;">
            <p style="color: white; margin: 0; font-size: 0.9rem;">📍 Mevcut konumunuzu kullanmak ister misiniz?</p>
        </div>
        """, unsafe_allow_html=True)
        
        # JavaScript ile GPS koordinatları alacak custom component
        st.markdown("""
        <script>
        function getLocation() {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    function(position) {
                        // Streamlit'e koordinatları gönder
                        window.parent.postMessage({
                            type: 'streamlit:setComponentValue',
                            value: {
                                lat: position.coords.latitude,
                                lon: position.coords.longitude
                            }
                        }, '*');
                        alert('Konum alındı: ' + position.coords.latitude + ', ' + position.coords.longitude);
                    },
                    function(error) {
                        alert('Konum alınamadı: ' + error.message);
                    }
                );
            } else {
                alert('Tarayıcınız konum özelliğini desteklemiyor.');
            }
        }
        </script>
        """, unsafe_allow_html=True)
        
        gps_info = st.info("ℹ️ GPS konum özelliği şu anda manuel olarak desteklenmektedir. Harita veya şehir seçimi ile devam edin.")
    
    st.divider()
    
    # Konum seçim modları
    location_mode = st.radio(
        "Konum seçim yöntemi:",
        ["🗺️ Haritadan Seç (Önerilen)", "🏙️ Şehir/İlçe Ara", "📍 Manuel Koordinat Gir"],
        horizontal=True
    )
    
    # Mod 1: Haritadan Seç (Ana yöntem)
    if location_mode == "🗺️ Haritadan Seç (Önerilen)":
        st.markdown("**Harita üzerinde olay yerini tıklayın:**")
        st.caption("🖱️ Sol tıklama: Konum seç | Çift tıklama: Yakınlaştır | Fare tekerleği: Zoom")
        
        # Daha büyük ve belirgin harita
        m = folium.Map(
            location=[st.session_state.selected_lat, st.session_state.selected_lon],
            zoom_start=7 if st.session_state.selected_city == "" else 12,
            tiles="OpenStreetMap",
            control_scale=True
        )
        
        # Seçili nokta işareti (kırmızı marker)
        folium.Marker(
            [st.session_state.selected_lat, st.session_state.selected_lon],
            popup=f"<b>Seçili Konum</b><br>{st.session_state.selected_lat:.5f}, {st.session_state.selected_lon:.5f}",
            tooltip="Seçili olay yeri",
            icon=folium.Icon(color='red', icon='tint', prefix='fa')
        ).add_to(m)
        
        # Harita göster (tam genişlikte, yüksek)
        map_data = st_folium(
            m,
            width=None,  # Tam genişlik
            height=500,  # Daha yüksek harita
            returned_objects=["last_clicked"],
            key="location_map"
        )
        
        # Tıklanan nokta varsa
        if map_data and map_data.get("last_clicked"):
            clicked_lat = map_data["last_clicked"]["lat"]
            clicked_lon = map_data["last_clicked"]["lng"]
            
            # Yeni bir nokta tıklandıysa
            if (abs(clicked_lat - st.session_state.selected_lat) > 0.0001 or 
                abs(clicked_lon - st.session_state.selected_lon) > 0.0001):
                
                st.session_state.selected_lat = clicked_lat
                st.session_state.selected_lon = clicked_lon
                
                # Reverse geocoding ile adres bul
                with st.spinner("📍 Adres bilgisi alınıyor..."):
                    result = reverse_geocode(clicked_lat, clicked_lon)
                    if result['success']:
                        st.session_state.selected_city = result['city'] or ""
                        st.session_state.selected_district = result['district'] or ""
                        st.success(f"✅ Konum seçildi: **{result['city']}** / {result['district']}")
                        st.caption(f"📍 Koordinat: {clicked_lat:.5f}, {clicked_lon:.5f}")
                    else:
                        st.warning(f"⚠️ Koordinat seçildi: ({clicked_lat:.5f}, {clicked_lon:.5f})")
                        st.caption("Adres bilgisi bulunamadı, lütfen manuel girin.")
                
                st.rerun()
        
        # Mevcut seçim göster
        if st.session_state.selected_city:
            st.success(f"**Seçili Konum:** {st.session_state.selected_city} / {st.session_state.selected_district or '-'}")
    
    # Mod 2: Şehir/İlçe Ara
    elif location_mode == "🏙️ Şehir/İlçe Ara":
        col_city1, col_city2, col_city3 = st.columns([2, 2, 1])
        with col_city1:
            city_input = st.selectbox(
                "İl Seçin",
                [""] + sorted(TURKEY_CITIES.keys()),
                key="city_selector",
                help="Türkiye'deki 81 ilden birini seçin"
            )
        with col_city2:
            district_input = st.text_input(
                "İlçe/Mahalle", 
                key="district_selector",
                placeholder="Örn. Merkez, Kadıköy",
                help="İlçe veya mahalle adını yazın"
            )
        with col_city3:
            find_btn = st.button("🔍 Konumu Bul", use_container_width=True, type="primary")
        
        if find_btn:
            if city_input:
                with st.spinner("🔍 Konum aranıyor..."):
                    result = geocode_address(city_input, district_input)
                    if result['success']:
                        st.session_state.selected_lat = result['latitude']
                        st.session_state.selected_lon = result['longitude']
                        st.session_state.selected_city = city_input
                        st.session_state.selected_district = district_input or ""
                        st.success(f"✅ Konum bulundu: {result['full_address'][:100]}")
                        st.rerun()
                    else:
                        # Fallback: Şehir merkezi
                        if city_input in TURKEY_CITIES:
                            lat, lon = TURKEY_CITIES[city_input]
                            st.session_state.selected_lat = lat
                            st.session_state.selected_lon = lon
                            st.session_state.selected_city = city_input
                            st.session_state.selected_district = district_input or ""
                            st.info(f"ℹ️ Şehir merkezi koordinatı kullanıldı")
                            st.rerun()
                        else:
                            st.error(f"❌ Konum bulunamadı: {result['error']}")
            else:
                st.warning("⚠️ Lütfen önce bir şehir seçin")
    
    # Mod 3: Manuel Koordinat
    else:
        st.caption("Bilinen koordinatları manuel olarak girin:")
        col_manual1, col_manual2, col_manual3 = st.columns([2, 2, 1])
        with col_manual1:
            manual_lat = st.number_input("Enlem", value=st.session_state.selected_lat, format="%.6f", step=0.000001)
        with col_manual2:
            manual_lon = st.number_input("Boylam", value=st.session_state.selected_lon, format="%.6f", step=0.000001)
        with col_manual3:
            find_address_btn = st.button("🔍 Adresi Bul", use_container_width=True, type="primary")
        
        if find_address_btn:
            with st.spinner("📍 Adres bilgisi alınıyor..."):
                result = reverse_geocode(manual_lat, manual_lon)
                if result['success']:
                    st.session_state.selected_lat = manual_lat
                    st.session_state.selected_lon = manual_lon
                    st.session_state.selected_city = result['city'] or ""
                    st.session_state.selected_district = result['district'] or ""
                    st.success(f"✅ Adres bulundu: {result['full_address'][:80]}")
                    st.rerun()
                else:
                    st.session_state.selected_lat = manual_lat
                    st.session_state.selected_lon = manual_lon
                    st.error(f"❌ Adres bulunamadı: {result['error']}")
                    st.caption("Koordinatlar kaydedildi, şehir/ilçe bilgisini manuel girin.")
    
    st.divider()
    
    # Bildirim formu
    st.markdown("### 📋 Olay Bildirim Formu")
    
    with st.form("report_form", clear_on_submit=True):
        # Konum özeti (salt okunur gösterim)
        st.markdown("#### 📍 Seçilen Konum")
        col_summary1, col_summary2, col_summary3 = st.columns(3)
        with col_summary1:
            st.info(f"**İl:** {st.session_state.selected_city or '❌ Belirtilmedi'}")
        with col_summary2:
            st.info(f"**İlçe:** {st.session_state.selected_district or '-'}")
        with col_summary3:
            st.info(f"**Koordinat:** {st.session_state.selected_lat:.5f}, {st.session_state.selected_lon:.5f}")
        
        st.caption("⚠️ Konum bilgileri yukarıda seçildi. Gerekirse aşağıdan manuel düzeltme yapabilirsiniz.")
        
        # Form alanları - manuel değiştirilebilir
        st.markdown("#### 📍 Konum Bilgileri (Düzeltme)")
        col1, col2 = st.columns(2)
        with col1:
            city = st.text_input("İl *", value=st.session_state.selected_city, placeholder="Örn. Zonguldak", help="Zorunlu alan")
            district = st.text_input("İlçe / Mahalle", value=st.session_state.selected_district, placeholder="Örn. Devrek")
        with col2:
            latitude = st.number_input("Enlem *", value=st.session_state.selected_lat, format="%.6f", help="Otomatik dolduruldu")
            longitude = st.number_input("Boylam *", value=st.session_state.selected_lon, format="%.6f", help="Otomatik dolduruldu")
        
        st.markdown("#### 📅 Olay Detayları")
        col3, col4 = st.columns(2)
        with col3:
            event_date = st.date_input("Olay Tarihi *", value=date.today())
            rainfall = st.number_input("Yağış Miktarı (mm)", min_value=0.0, value=0.0, step=1.0, 
                                       help="Biliniyorsa günlük yağış miktarını girin")
        with col4:
            severity = st.selectbox("Gözlenen Etki *", [
                "Su birikintisi",
                "Yolu etkileyen taşkın",
                "Bina / iş yeri etkilenmiş",
                "Can güvenliği riski bildirildi"
            ], help="Olayın ciddiyetini seçin")
            image = st.file_uploader("Olay Fotoğrafı", type=["jpg", "jpeg", "png"], 
                                     help="Varsa olay yerinden fotoğraf yükleyin")
        
        st.markdown("#### 📄 Açıklama")
        description = st.text_area("Olay Açıklaması", placeholder="Gözlemlenen durumu, etkilenen alanı ve diğer önemli detayları yazın...", 
                                   height=120)
        
        col_btn1, col_btn2, col_btn3 = st.columns([3, 1, 1])
        with col_btn2:
            submitted = st.form_submit_button("✅ Kaydı Oluştur", type="primary", use_container_width=True)
        with col_btn3:
            st.form_submit_button("🔄 Temizle", use_container_width=True)

    if submitted:
        if not city.strip():
            st.error("❌ İl alanı zorunludur. Lütfen doldurun.")
        else:
            image_path = None
            if image is not None:
                safe_name = f"report_{date.today().isoformat()}_{image.name.replace(' ', '_')}"
                target = UPLOAD_DIR / safe_name
                target.write_bytes(image.getbuffer())
                image_path = str(target.relative_to(BASE_DIR))
            new_id = add_report({
                "city": city.strip(), "district": district.strip(),
                "latitude": latitude, "longitude": longitude,
                "event_date": event_date.isoformat(),
                "rainfall_mm": rainfall if rainfall > 0 else None,
                "severity": severity, "description": description,
                "image_path": image_path,
                "image_review": "İnsan doğrulaması bekliyor" if image_path else "Fotoğraf yok"
            })
            st.success(f"✅ Kayıt başarıyla oluşturuldu. Kayıt Numarası: **{new_id}**")
            st.balloons()
            st.rerun()

    st.divider()
    st.markdown("### 🌦️ Geçmiş Yağış Verisi Sorgulama")
    st.caption("⚠️ Open-Meteo tarihsel yeniden analiz verisidir; yerel ölçüm istasyonunun kesin saha ölçümü değildir.")
    
    w1, w2, w3, w4 = st.columns([2, 2, 2, 1])
    with w1:
        wx_lat = st.number_input("Enlem", value=41.2194, format="%.5f", key="wxlat")
    with w2:
        wx_lon = st.number_input("Boylam", value=31.9550, format="%.5f", key="wxlon")
    with w3:
        wx_date = st.date_input("Tarih", value=date.today(), key="wxdate")
    with w4:
        query_btn = st.button("🔍 Sorgula", use_container_width=True)
    
    if query_btn:
        with st.spinner("Yağış verisi alınıyor..."):
            try:
                amount = historical_rainfall(wx_lat, wx_lon, wx_date)
                if amount is None:
                    st.warning("⚠️ Bu tarih için yağış verisi bulunamadı.")
                else:
                    st.success(f"☔ **{wx_date.strftime('%d.%m.%Y')}** tarihinde tahmini günlük yağış: **{amount} mm**")
            except Exception as exc:
                st.error(f"❌ Yağış verisi alınamadı: {exc}")

with tab2:
    st.markdown("### 🗺️ Türkiye Taşkın Hafızası Haritası")
    
    if reports.empty:
        st.warning("⚠️ Haritada gösterecek kayıt bulunmamaktadır. Lütfen önce **Yeni Olay Kaydı** sekmesinden kayıt ekleyin.")
        st.info("💡 İpucu: Taşkın veya su birikintisi gözlemlediğiniz bölgeleri kaydederek risk haritası oluşturabilirsiniz.")
    else:
        col_map1, col_map2 = st.columns([3, 1])
        with col_map2:
            st.markdown("#### 📌 Harita Bilgisi")
            st.metric("Haritadaki Nokta", len(reports))
            
            # Şehir bazlı dağılım
            st.markdown("**Şehir Dağılımı:**")
            city_counts = reports['city'].value_counts().head(5)
            for city_name, count in city_counts.items():
                st.markdown(f"• {city_name}: {count} kayıt")
        
        with col_map1:
            center = [39.0, 35.0]
            m = folium.Map(location=center, zoom_start=6, tiles="OpenStreetMap")
            
            for _, row in reports.iterrows():
                # Ciddiyet seviyesine göre renk
                color_map = {
                    "Su birikintisi": "#4a90e2",
                    "Yolu etkileyen taşkın": "#f39c12",
                    "Bina / iş yeri etkilenmiş": "#e67e22",
                    "Can güvenliği riski bildirildi": "#c0392b"
                }
                marker_color = color_map.get(row['severity'], "#4a90e2")
                
                popup_html = f"""
                <div style="font-family: Arial; min-width: 200px;">
                    <h4 style="color: #1e3a5f; margin-bottom: 8px;">{row['city']} / {row['district'] or '-'}</h4>
                    <p style="margin: 4px 0;"><strong>Tarih:</strong> {row['event_date']}</p>
                    <p style="margin: 4px 0;"><strong>Etki:</strong> {row['severity']}</p>
                    <p style="margin: 4px 0;"><strong>Yağış:</strong> {row['rainfall_mm'] if pd.notna(row['rainfall_mm']) else 'bilinmiyor'} mm</p>
                    <p style="margin: 4px 0; color: #666; font-size: 0.85em;">{row['description'][:100] if row.get('description') else 'Açıklama yok'}...</p>
                </div>
                """
                
                folium.CircleMarker(
                    location=[row["latitude"], row["longitude"]], 
                    radius=10,
                    color=marker_color, 
                    fill=True, 
                    fill_opacity=0.7,
                    weight=2,
                    popup=folium.Popup(popup_html, max_width=300)
                ).add_to(m)
            
            st_folium(m, use_container_width=True, height=600)

with tab3:
    st.markdown("### 📊 Tekrarlayan Olaylar ve Risk Analizi")
    
    if reports.empty:
        st.info("📋 Analiz yapabilmek için henüz yeterli kayıt bulunmamaktadır. Sistem kullanıma başladıkça bu bölümde tekrarlayan olaylar ve risk analizleri görüntülenecektir.")
    else:
        # Tekrarlayan bölgeler analizi
        summary = (reports.groupby(["city", "district"], dropna=False)
                   .agg(
                       olay_sayisi=("id", "count"), 
                       son_olay=("event_date", "max"),
                       ortalama_yagis_mm=("rainfall_mm", lambda x: x.mean() if x.notna().any() else None)
                   )
                   .reset_index())
        
        summary["inceleme_onceligi"] = summary["olay_sayisi"].apply(
            lambda n: "🔴 Yüksek" if n >= 3 else ("🟡 Orta" if n == 2 else "🟢 Takip")
        )
        summary = summary.sort_values("olay_sayisi", ascending=False)
        
        # Ortalama yağış formatı
        summary["ortalama_yagis_mm"] = summary["ortalama_yagis_mm"].apply(
            lambda x: f"{x:.1f}" if pd.notna(x) else "—"
        )
        
        # Kolon isimlerini düzenle
        summary_display = summary.rename(columns={
            "city": "İl",
            "district": "İlçe/Mahalle",
            "olay_sayisi": "Olay Sayısı",
            "son_olay": "Son Olay Tarihi",
            "ortalama_yagis_mm": "Ort. Yağış (mm)",
            "inceleme_onceligi": "İnceleme Önceliği"
        })
        
        st.markdown("#### 🎯 Öncelikli İnceleme Gereken Bölgeler")
        st.dataframe(
            summary_display, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Olay Sayısı": st.column_config.NumberColumn(
                    "Olay Sayısı",
                    help="Bu bölgede kayıtlı toplam olay sayısı",
                    format="%d"
                ),
                "İnceleme Önceliği": st.column_config.TextColumn(
                    "İnceleme Önceliği",
                    help="Olay sayısına göre belirlenen öncelik seviyesi"
                )
            }
        )
        
        st.caption("⚠️ Öncelik etiketi yalnızca kayıt tekrar sayısına dayanır. Gerçek taşkın riski veya altyapı arızası teşhisi için detaylı saha çalışması gereklidir.")
        
        st.divider()
        
        # Tüm kayıtlar tablosu
        st.markdown("#### 📋 Tüm Kayıtlar")
        
        # Filtreleme seçenekleri
        col_filter1, col_filter2, col_filter3 = st.columns(3)
        with col_filter1:
            city_filter = st.multiselect(
                "İl Filtresi",
                options=sorted(reports["city"].unique()),
                default=None
            )
        with col_filter2:
            severity_filter = st.multiselect(
                "Etki Seviyesi Filtresi",
                options=sorted(reports["severity"].unique()),
                default=None
            )
        with col_filter3:
            date_sort = st.selectbox(
                "Sıralama",
                ["En Yeni → En Eski", "En Eski → En Yeni"]
            )
        
        # Filtreleri uygula
        filtered_reports = reports.copy()
        if city_filter:
            filtered_reports = filtered_reports[filtered_reports["city"].isin(city_filter)]
        if severity_filter:
            filtered_reports = filtered_reports[filtered_reports["severity"].isin(severity_filter)]
        
        # Sıralama
        if date_sort == "En Yeni → En Eski":
            filtered_reports = filtered_reports.sort_values("event_date", ascending=False)
        else:
            filtered_reports = filtered_reports.sort_values("event_date", ascending=True)
        
        # Görüntüleme için sütunları düzenle
        display_reports = filtered_reports.drop(columns=["image_path"], errors="ignore")
        display_reports = display_reports.rename(columns={
            "id": "ID",
            "city": "İl",
            "district": "İlçe/Mahalle",
            "latitude": "Enlem",
            "longitude": "Boylam",
            "event_date": "Olay Tarihi",
            "rainfall_mm": "Yağış (mm)",
            "severity": "Etki Seviyesi",
            "description": "Açıklama",
            "image_review": "Fotoğraf Durumu",
            "created_at": "Kayıt Tarihi"
        })
        
        st.dataframe(display_reports, use_container_width=True, hide_index=True)
        st.caption(f"Toplam {len(filtered_reports)} kayıt görüntüleniyor.")
        
        # CSV indirme
        csv = filtered_reports.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            label="📥 Kayıtları CSV Olarak İndir",
            data=csv,
            file_name=f"rainmemory_kayitlar_{date.today().isoformat()}.csv",
            mime="text/csv",
            use_container_width=False
        )

st.divider()

# Footer
col_footer1, col_footer2, col_footer3 = st.columns([2, 1, 1])
with col_footer1:
    st.caption("🌧️ **RainMemory** · Şehrin Yağmur Hafızası · Taşkın Kayıt ve Karar Destek Sistemi")
with col_footer2:
    st.caption("📅 Versiyon: MVP 1.0")
with col_footer3:
    st.caption(f"📊 Toplam Kayıt: {len(reports)}")

st.caption("⚠️ Not: Veriler kullanıcı bildirimi veya demo olabilir. Her kaydın kaynağı ve doğrulama durumu ayrıca tutulmalıdır.")
