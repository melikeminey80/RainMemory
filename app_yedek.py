from datetime import date, datetime, timedelta
from pathlib import Path
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go
import plotly.express as px

from database import init_db, get_reports, get_dashboard_stats
from iyilestirme_takibi import iyilestirme_takibi_sayfasi

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Sayfa yapılandırması
st.set_page_config(
    page_title="RainMemory | Urban Intelligence Platform",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()

# Custom CSS - Premium Dark Theme
st.markdown("""
<style>
    /* Ana renkler */
    :root {
        --bg-primary: #101C2C;
        --bg-sidebar: #0B1522;
        --bg-panel: #172A40;
        --bg-panel-secondary: #1D344B;
        --accent-teal: #20B8AA;
        --text-primary: #E7EDF4;
        --text-secondary: #AFC0D0;
        --warning: #F0B85A;
    }
    
    /* Ana arka plan */
    .main {
        background-color: #101C2C;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0B1522;
        border-right: 1px solid #1D344B;
    }
    
    [data-testid="stSidebar"] .css-1d391kg {
        padding-top: 2rem;
    }
    
    /* Logo ve başlık */
    .sidebar-logo {
        padding: 1.5rem 1rem;
        margin-bottom: 2rem;
        border-bottom: 1px solid #1D344B;
    }
    
    .sidebar-logo h1 {
        color: #E7EDF4;
        font-size: 1.5rem;
        font-weight: 600;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .sidebar-logo p {
        color: #AFC0D0;
        font-size: 0.7rem;
        margin: 0.5rem 0 0 0;
        letter-spacing: 1.5px;
        font-weight: 500;
        text-transform: uppercase;
    }
    
    /* Metrikler */
    [data-testid="stMetricValue"] {
        color: #E7EDF4;
        font-size: 2.25rem;
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        color: #AFC0D0;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    div[data-testid="metric-container"] {
        background-color: #172A40;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #1D344B;
    }
    
    /* Başlıklar */
    h1, h2, h3, h4, h5, h6 {
        color: #E7EDF4 !important;
        font-weight: 600 !important;
        letter-spacing: -0.5px;
    }
    
    h1 {
        font-size: 2rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* Paneller */
    .panel {
        background-color: #172A40;
        border: 1px solid #1D344B;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .panel-header {
        color: #E7EDF4;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid #1D344B;
        letter-spacing: -0.3px;
    }
    
    /* Badge */
    .badge {
        display: inline-block;
        padding: 0.35rem 0.85rem;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
    }
    
    .badge-demo {
        background-color: rgba(240, 184, 90, 0.1);
        color: #F0B85A;
        border: 1px solid rgba(240, 184, 90, 0.3);
    }
    
    .badge-teal {
        background-color: rgba(32, 184, 170, 0.1);
        color: #20B8AA;
        border: 1px solid rgba(32, 184, 170, 0.3);
    }
    
    /* Text */
    p, span, div {
        color: #AFC0D0;
    }
    
    /* Dataframe */
    .stDataFrame {
        background-color: #172A40;
        border: 1px solid #1D344B;
        border-radius: 8px;
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #20B8AA;
        color: #0B1522;
        border: none;
        border-radius: 6px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
        letter-spacing: 0.3px;
    }
    
    .stButton > button:hover {
        background-color: #1A9A8E;
        box-shadow: 0 4px 12px rgba(32, 184, 170, 0.3);
    }
    
    /* Buttons - Secondary */
    .stButton > button[kind="secondary"] {
        background-color: transparent;
        color: #AFC0D0;
        border: 1px solid #1D344B;
    }
    
    .stButton > button[kind="secondary"]:hover {
        background-color: #172A40;
        border-color: #20B8AA;
        color: #E7EDF4;
        box-shadow: none;
    }
    
    /* Active menu button */
    .stButton > button[kind="primary"] {
        background-color: #172A40;
        color: #20B8AA;
        border: 1px solid #20B8AA;
        border-left: 3px solid #20B8AA;
    }
    
    /* Info boxes */
    .stAlert {
        background-color: #172A40;
        border: 1px solid #1D344B;
        border-left: 4px solid #20B8AA;
        color: #E7EDF4;
    }
    
    /* Divider */
    hr {
        border-color: #1D344B;
        margin: 2rem 0;
    }
    
    /* Header section */
    .header-section {
        margin-bottom: 2.5rem;
    }
    
    .header-title {
        color: #E7EDF4;
        font-size: 2rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }
    
    .header-subtitle {
        color: #AFC0D0;
        font-size: 0.95rem;
        margin-bottom: 0;
        font-weight: 400;
    }
    
    /* Recent items */
    .recent-item {
        background-color: #1D344B;
        padding: 0.875rem 1rem;
        border-radius: 6px;
        margin-bottom: 0.625rem;
        border-left: 3px solid #20B8AA;
        transition: all 0.2s ease;
    }
    
    .recent-item:hover {
        background-color: #233752;
    }
    
    .recent-item-title {
        font-weight: 600;
        color: #E7EDF4;
        margin-bottom: 0.25rem;
        font-size: 0.9rem;
    }
    
    .recent-item-meta {
        font-size: 0.8rem;
        color: #AFC0D0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigasyon
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <h1>RainMemory</h1>
        <p>Urban Intelligence Platform</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigasyon state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Genel Bakış"
    
    # Menü öğeleri
    menu_items = [
        "Genel Bakış",
        "Yağmur Haritası",
        "Akıllı Yağmur Hafızası",
        "Önceliklendirme",
        "Yeni Bildirim",
        "Bildirim Doğrulama",
        "İyileştirme Takibi",
        "Raporlar"
    ]
    
    for item_name in menu_items:
        if st.button(
            item_name,
            key=item_name,
            use_container_width=True,
            type="primary" if st.session_state.current_page == item_name else "secondary"
        ):
            st.session_state.current_page = item_name
            st.rerun()
    
    st.markdown("---")
    st.markdown('<span class="badge badge-demo">Demo Ortamı</span>', unsafe_allow_html=True)

# Ana içerik - Genel Bakış
if st.session_state.current_page == "Genel Bakış":
    # Header
    st.markdown("""
    <div class="header-section">
        <h1 class="header-title">Genel Bakış</h1>
        <p class="header-subtitle">Şehrinizin taşkın ve yağış durumunun anlık özeti</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Veri çekimi
    reports = get_reports()
    stats = get_dashboard_stats()
    
    # KPI'lar - İyileştirilmiş
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="TOPLAM OLAY KAYDI",
            value=stats['total_reports']
        )
    
    with col2:
        if not reports.empty:
            repeated = reports.groupby(["city", "district"], dropna=False).size()
            repeated_count = int((repeated >= 2).sum())
        else:
            repeated_count = 0
        st.metric(
            label="TEKRARLAYAN BÖLGE",
            value=repeated_count
        )
    
    with col3:
        if not reports.empty:
            city_count = int(reports["city"].nunique())
        else:
            city_count = 0
        st.metric(
            label="KAYITLI ŞEHİR",
            value=city_count
        )
    
    with col4:
        if not reports.empty and reports["rainfall_mm"].notna().any():
            # Sadece null olmayan değerleri hesapla
            valid_rainfall = reports["rainfall_mm"].dropna()
            avg_rain = valid_rainfall.mean()
            rain_display = f"{avg_rain:.1f} mm"
        else:
            rain_display = "— mm"
        st.metric(
            label="ORTALAMA YAĞIŞ",
            value=rain_display
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Orta bölüm - 2 kolon
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown('<div class="panel-header">Olay Yoğunluğu Haritası</div>', unsafe_allow_html=True)
        
        if reports.empty:
            st.markdown("""
            <div style="
                background-color: #172A40;
                border: 1px solid #1D344B;
                border-radius: 8px;
                padding: 3rem;
                text-align: center;
                color: #AFC0D0;
            ">
                <p style="margin: 0; font-size: 1rem;">Henüz kayıt bulunmuyor</p>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.875rem;">Yeni bildirim ekleyerek başlayın</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Harita - API anahtarı gerektirmeyen OpenStreetMap
            center_lat = reports["latitude"].mean()
            center_lon = reports["longitude"].mean()
            
            m = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=6,
                tiles="OpenStreetMap",
                attr="OpenStreetMap"
            )
            
            # Markerlar - Şiddete göre renklendirme
            for _, row in reports.iterrows():
                severity_colors = {
                    "Su birikintisi": "#20B8AA",
                    "Yolu etkileyen taşkın": "#F0B85A",
                    "Bina / iş yeri etkilenmiş": "#FF7043",
                    "Can güvenliği riski bildirildi": "#EF5350"
                }
                color = severity_colors.get(row['severity'], "#20B8AA")
                
                # Popup içeriği
                popup_html = f"""
                <div style="font-family: sans-serif; min-width: 180px;">
                    <div style="font-weight: 600; margin-bottom: 0.5rem; color: #1e3a5f;">
                        {row['city']} / {row['district'] or '-'}
                    </div>
                    <div style="font-size: 0.875rem; color: #666; margin-bottom: 0.25rem;">
                        {row['severity']}
                    </div>
                    <div style="font-size: 0.8rem; color: #999;">
                        {row['event_date']}
                    </div>
                </div>
                """
                
                folium.CircleMarker(
                    location=[row["latitude"], row["longitude"]],
                    radius=9,
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.8,
                    weight=2,
                    popup=folium.Popup(popup_html, max_width=250)
                ).add_to(m)
            
            st_folium(m, width=None, height=450, key="overview_map")
    
    with col_right:
        st.markdown('<div class="panel-header">Son Bildirimler</div>', unsafe_allow_html=True)
        
        if reports.empty:
            st.markdown("""
            <div style="
                background-color: #1D344B;
                padding: 1rem;
                border-radius: 6px;
                text-align: center;
                color: #AFC0D0;
                font-size: 0.875rem;
            ">
                Henüz bildirim yok
            </div>
            """, unsafe_allow_html=True)
        else:
            # Son 5 bildirim
            recent = reports.head(5)
            for idx, row in recent.iterrows():
                # Durum badge'i
                status_display = row.get('status', 'new')
                status_labels = {
                    'new': 'Yeni',
                    'verified': 'Doğrulandı',
                    'reviewing': 'İnceleniyor',
                    'invalid': 'Geçersiz'
                }
                status_text = status_labels.get(status_display, 'Yeni')
                
                st.markdown(f"""
                <div class="recent-item">
                    <div class="recent-item-title">{row['city']} / {row['district'] or '-'}</div>
                    <div class="recent-item-meta">
                        {row['severity']} · {row['event_date']}
                        <span style="
                            margin-left: 0.5rem;
                            padding: 0.15rem 0.5rem;
                            background-color: rgba(32, 184, 170, 0.1);
                            color: #20B8AA;
                            border-radius: 3px;
                            font-size: 0.7rem;
                            font-weight: 600;
                        ">{status_text}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Alt bölüm - Grafikler
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown('<div class="panel-header">Tekrarlayan Sorun Bölgeleri</div>', unsafe_allow_html=True)
        
        if not reports.empty and len(reports) > 0:
            # Şehir bazlı grupla
            city_counts = reports['city'].value_counts().head(5)
            
            if len(city_counts) > 0:
                fig = go.Figure(data=[
                    go.Bar(
                        x=city_counts.values,
                        y=city_counts.index,
                        orientation='h',
                        marker=dict(
                            color='#20B8AA',
                            line=dict(color='#1A9A8E', width=1)
                        ),
                        hovertemplate='<b>%{y}</b><br>Olay Sayısı: %{x}<extra></extra>'
                    )
                ])
                
                fig.update_layout(
                    plot_bgcolor='#172A40',
                    paper_bgcolor='#172A40',
                    font=dict(color='#E7EDF4', family='sans-serif', size=11),
                    xaxis=dict(
                        showgrid=True,
                        gridcolor='#1D344B',
                        title=dict(
                            text="Olay Sayısı",
                            font=dict(size=11, color='#AFC0D0')
                        ),
                        tickfont=dict(size=10)
                    ),
                    yaxis=dict(
                        showgrid=False,
                        title="",
                        tickfont=dict(size=10)
                    ),
                    height=320,
                    margin=dict(l=10, r=10, t=10, b=40),
                    hoverlabel=dict(
                        bgcolor='#1D344B',
                        font_size=11,
                        font_family='sans-serif'
                    )
                )
                
                st.plotly_chart(fig, use_container_width=True, key="city_chart")
            else:
                st.info("Yeterli veri yok")
        else:
            st.info("Veri bulunmuyor")
    
    with col_chart2:
        st.markdown('<div class="panel-header">Olay Dağılımı (Şiddet)</div>', unsafe_allow_html=True)
        
        if not reports.empty and len(reports) > 0:
            severity_counts = reports['severity'].value_counts()
            
            if len(severity_counts) > 0:
                colors = ['#20B8AA', '#F0B85A', '#FF7043', '#EF5350']
                
                fig = go.Figure(data=[
                    go.Pie(
                        labels=severity_counts.index,
                        values=severity_counts.values,
                        hole=0.45,
                        marker=dict(
                            colors=colors[:len(severity_counts)],
                            line=dict(color='#172A40', width=2)
                        ),
                        textfont=dict(color='#E7EDF4', family='sans-serif', size=11),
                        hovertemplate='<b>%{label}</b><br>Sayı: %{value}<br>Oran: %{percent}<extra></extra>'
                    )
                ])
                
                fig.update_layout(
                    plot_bgcolor='#172A40',
                    paper_bgcolor='#172A40',
                    font=dict(color='#E7EDF4', family='sans-serif', size=11),
                    showlegend=True,
                    legend=dict(
                        orientation="v",
                        yanchor="middle",
                        y=0.5,
                        xanchor="left",
                        x=1.05,
                        font=dict(size=10),
                        bgcolor='rgba(0,0,0,0)'
                    ),
                    height=320,
                    margin=dict(l=10, r=10, t=10, b=10),
                    hoverlabel=dict(
                        bgcolor='#1D344B',
                        font_size=11,
                        font_family='sans-serif'
                    )
                )
                
                st.plotly_chart(fig, use_container_width=True, key="severity_chart")
            else:
                st.info("Yeterli veri yok")
        else:
            st.info("Veri bulunmuyor")

# Yağmur Haritası Sayfası
elif st.session_state.current_page == "Yağmur Haritası":
    st.markdown("""
    <div class="header-section">
        <h1 class="header-title">Yağmur Haritası</h1>
        <p class="header-subtitle">Tüm olay kayıtlarının interaktif harita görünümü</p>
    </div>
    """, unsafe_allow_html=True)
    
    reports = get_reports()
    
    if reports.empty:
        st.markdown("""
        <div style="
            background-color: #172A40;
            border: 1px solid #1D344B;
            border-radius: 8px;
            padding: 3rem;
            text-align: center;
            color: #AFC0D0;
        ">
            <p style="margin: 0; font-size: 1.1rem; font-weight: 600;">Henüz olay kaydı bulunmuyor</p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Yeni bildirim ekleyerek haritayı oluşturmaya başlayın</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Filtreler
        st.markdown('<div class="panel-header">Filtreler</div>', unsafe_allow_html=True)
        
        col_filter1, col_filter2, col_filter3 = st.columns([2, 2, 2])
        
        with col_filter1:
            # Şehir filtresi
            cities = ["Tümü"] + sorted(reports["city"].unique().tolist())
            selected_city = st.selectbox("Şehir", cities, key="map_city_filter")
        
        with col_filter2:
            # Şiddet filtresi
            severities = ["Tümü"] + sorted(reports["severity"].unique().tolist())
            selected_severity = st.selectbox("Olay Şiddeti", severities, key="map_severity_filter")
        
        with col_filter3:
            # Tarih aralığı
            if not reports.empty:
                min_date = pd.to_datetime(reports["event_date"]).min().date()
                max_date = pd.to_datetime(reports["event_date"]).max().date()
                
                date_range = st.date_input(
                    "Tarih Aralığı",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="map_date_filter"
                )
        
        # Filtreleme uygula
        filtered_reports = reports.copy()
        
        if selected_city != "Tümü":
            filtered_reports = filtered_reports[filtered_reports["city"] == selected_city]
        
        if selected_severity != "Tümü":
            filtered_reports = filtered_reports[filtered_reports["severity"] == selected_severity]
        
        if 'date_range' in locals() and len(date_range) == 2:
            start_date, end_date = date_range
            filtered_reports["event_date_dt"] = pd.to_datetime(filtered_reports["event_date"])
            filtered_reports = filtered_reports[
                (filtered_reports["event_date_dt"].dt.date >= start_date) &
                (filtered_reports["event_date_dt"].dt.date <= end_date)
            ]
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # İstatistikler
        col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
        
        with col_stat1:
            st.metric("FİLTRELENEN OLAY", len(filtered_reports))
        
        with col_stat2:
            if not filtered_reports.empty:
                unique_cities = filtered_reports["city"].nunique()
                st.metric("ŞEHİR", unique_cities)
            else:
                st.metric("ŞEHİR", 0)
        
        with col_stat3:
            if not filtered_reports.empty and filtered_reports["rainfall_mm"].notna().any():
                avg_rain = filtered_reports["rainfall_mm"].dropna().mean()
                st.metric("ORT. YAĞIŞ", f"{avg_rain:.1f} mm")
            else:
                st.metric("ORT. YAĞIŞ", "— mm")
        
        with col_stat4:
            if not filtered_reports.empty:
                high_severity = len(filtered_reports[
                    filtered_reports["severity"].isin([
                        "Bina / iş yeri etkilenmiş",
                        "Can güvenliği riski bildirildi"
                    ])
                ])
                st.metric("CİDDİ OLAY", high_severity)
            else:
                st.metric("CİDDİ OLAY", 0)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Harita
        if filtered_reports.empty:
            st.warning("Seçili filtrelere uygun kayıt bulunamadı")
        else:
            st.markdown('<div class="panel-header">İnteraktif Harita</div>', unsafe_allow_html=True)
            
            # Merkez hesapla
            center_lat = filtered_reports["latitude"].mean()
            center_lon = filtered_reports["longitude"].mean()
            
            # Zoom seviyesini şehir sayısına göre ayarla
            zoom_level = 6 if len(filtered_reports["city"].unique()) > 1 else 10
            
            m = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom_level,
                tiles="OpenStreetMap",
                attr="OpenStreetMap"
            )
            
            # Markerları ekle
            severity_colors = {
                "Su birikintisi": "#20B8AA",
                "Yolu etkileyen taşkın": "#F0B85A",
                "Bina / iş yeri etkilenmiş": "#FF7043",
                "Can güvenliği riski bildirildi": "#EF5350"
            }
            
            for _, row in filtered_reports.iterrows():
                color = severity_colors.get(row['severity'], "#20B8AA")
                
                # Detaylı popup
                popup_html = f"""
                <div style="font-family: sans-serif; min-width: 220px; padding: 0.5rem;">
                    <div style="font-weight: 700; font-size: 1rem; margin-bottom: 0.75rem; color: #1e3a5f; border-bottom: 2px solid {color}; padding-bottom: 0.5rem;">
                        {row['city']} / {row['district'] or '-'}
                    </div>
                    <div style="margin-bottom: 0.5rem;">
                        <span style="font-weight: 600; color: #666;">Şiddet:</span>
                        <span style="color: #333;">{row['severity']}</span>
                    </div>
                    <div style="margin-bottom: 0.5rem;">
                        <span style="font-weight: 600; color: #666;">Tarih:</span>
                        <span style="color: #333;">{row['event_date']}</span>
                    </div>
                    {f'''<div style="margin-bottom: 0.5rem;">
                        <span style="font-weight: 600; color: #666;">Yağış:</span>
                        <span style="color: #333;">{row['rainfall_mm']:.1f} mm</span>
                    </div>''' if pd.notna(row['rainfall_mm']) else ''}
                    {f'''<div style="margin-bottom: 0.5rem;">
                        <span style="font-weight: 600; color: #666;">Durum:</span>
                        <span style="color: #333;">{row.get('status', 'new').title()}</span>
                    </div>''' if 'status' in row else ''}
                    {f'''<div style="margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid #eee; color: #666; font-size: 0.85rem;">
                        {row['description'][:100]}...
                    </div>''' if pd.notna(row.get('description')) and row['description'] else ''}
                </div>
                """
                
                folium.CircleMarker(
                    location=[row["latitude"], row["longitude"]],
                    radius=10,
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.8,
                    weight=2,
                    popup=folium.Popup(popup_html, max_width=300)
                ).add_to(m)
            
            st_folium(m, width=None, height=600, key="full_map")
            
            # Alt detaylar
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="panel-header">Olay Listesi</div>', unsafe_allow_html=True)
            
            # Tablo görünümü
            display_reports = filtered_reports[[
                "id", "city", "district", "event_date", "severity", "rainfall_mm"
            ]].copy()
            
            display_reports = display_reports.rename(columns={
                "id": "ID",
                "city": "Şehir",
                "district": "İlçe",
                "event_date": "Tarih",
                "severity": "Şiddet",
                "rainfall_mm": "Yağış (mm)"
            })
            
            st.dataframe(
                display_reports,
                use_container_width=True,
                hide_index=True,
                height=300
            )

# Akıllı Yağmur Hafızası Sayfası
elif st.session_state.current_page == "Akıllı Yağmur Hafızası":
    st.markdown("""
    <div class="header-section">
        <h1 class="header-title">Akıllı Yağmur Hafızası</h1>
        <p class="header-subtitle">Tekrarlayan sorun bölgelerinin tespiti ve analizi</p>
    </div>
    """, unsafe_allow_html=True)
    
    reports = get_reports()
    
    if reports.empty:
        st.markdown("""
        <div style="
            background-color: #172A40;
            border: 1px solid #1D344B;
            border-radius: 8px;
            padding: 3rem;
            text-align: center;
            color: #AFC0D0;
        ">
            <p style="margin: 0; font-size: 1.1rem; font-weight: 600;">Henüz olay kaydı bulunmuyor</p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Yeterli veri biriktiğinde tekrarlayan bölgeler otomatik tespit edilecektir</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Yakınlık eşiği ayarı
        st.markdown('<div class="panel-header">Analiz Parametreleri</div>', unsafe_allow_html=True)
        
        col_param1, col_param2, col_param3 = st.columns([2, 2, 4])
        
        with col_param1:
            proximity_km = st.slider(
                "Yakınlık Eşiği (km)",
                min_value=0.5,
                max_value=10.0,
                value=2.0,
                step=0.5,
                help="Bu mesafe içindeki olaylar aynı bölge sayılır"
            )
        
        with col_param2:
            min_events = st.slider(
                "Min. Olay Sayısı",
                min_value=2,
                max_value=5,
                value=2,
                help="Tekrarlayan kabul edilmesi için gereken minimum olay"
            )
        
        # Yakınlık analizi - Basit koordinat gruplaması
        from math import radians, sin, cos, sqrt, atan2
        
        def haversine_distance(lat1, lon1, lat2, lon2):
            """İki koordinat arası mesafe (km)"""
            R = 6371  # Dünya yarıçapı km
            
            dlat = radians(lat2 - lat1)
            dlon = radians(lon2 - lon1)
            a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
            c = 2 * atan2(sqrt(a), sqrt(1-a))
            
            return R * c
        
        # Hotspot tespiti
        hotspots = []
        processed = set()
        
        for idx1, row1 in reports.iterrows():
            if idx1 in processed:
                continue
            
            # Bu nokta etrafındaki olayları bul
            cluster = [idx1]
            cluster_rows = [row1]
            
            for idx2, row2 in reports.iterrows():
                if idx2 == idx1 or idx2 in processed:
                    continue
                
                dist = haversine_distance(
                    row1['latitude'], row1['longitude'],
                    row2['latitude'], row2['longitude']
                )
                
                if dist <= proximity_km:
                    cluster.append(idx2)
                    cluster_rows.append(row2)
            
            # Min olay sayısını karşılıyorsa hotspot
            if len(cluster) >= min_events:
                processed.update(cluster)
                
                # Hotspot bilgileri
                cluster_df = pd.DataFrame(cluster_rows)
                
                hotspot_info = {
                    'id': len(hotspots) + 1,
                    'center_lat': cluster_df['latitude'].mean(),
                    'center_lon': cluster_df['longitude'].mean(),
                    'event_count': len(cluster),
                    'cities': cluster_df['city'].unique().tolist(),
                    'districts': cluster_df['district'].dropna().unique().tolist(),
                    'first_event': cluster_df['event_date'].min(),
                    'last_event': cluster_df['event_date'].max(),
                    'severities': cluster_df['severity'].tolist(),
                    'avg_rainfall': cluster_df['rainfall_mm'].dropna().mean() if cluster_df['rainfall_mm'].notna().any() else None,
                    'event_ids': cluster
                }
                
                hotspots.append(hotspot_info)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Özet istatistikler
        col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
        
        with col_stat1:
            st.metric("TOPLAM OLAY", len(reports))
        
        with col_stat2:
            st.metric("HOTSPOT BÖLGE", len(hotspots))
        
        with col_stat3:
            clustered_events = sum(h['event_count'] for h in hotspots)
            st.metric("GRUPLANMIŞ OLAY", clustered_events)
        
        with col_stat4:
            if hotspots:
                max_events = max(h['event_count'] for h in hotspots)
                st.metric("EN YOĞUN BÖLGE", f"{max_events} olay")
            else:
                st.metric("EN YOĞUN BÖLGE", "—")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if not hotspots:
            st.warning(f"Seçili parametrelerde ({proximity_km} km, min {min_events} olay) tekrarlayan bölge tespit edilemedi. Parametreleri ayarlayın.")
        else:
            # İki kolon: Harita ve Liste
            col_map, col_list = st.columns([3, 2])
            
            with col_map:
                st.markdown('<div class="panel-header">Hotspot Haritası</div>', unsafe_allow_html=True)
                
                # Harita
                center_lat = reports['latitude'].mean()
                center_lon = reports['longitude'].mean()
                
                m = folium.Map(
                    location=[center_lat, center_lon],
                    zoom_start=7,
                    tiles="OpenStreetMap"
                )
                
                # Hotspot bölgelerini çiz
                for hotspot in hotspots:
                    # Hotspot merkezi
                    folium.CircleMarker(
                        location=[hotspot['center_lat'], hotspot['center_lon']],
                        radius=15,
                        color='#EF5350',
                        fill=True,
                        fillColor='#EF5350',
                        fillOpacity=0.3,
                        weight=3,
                        popup=f"""
                        <b>Hotspot #{hotspot['id']}</b><br>
                        Olay Sayısı: {hotspot['event_count']}<br>
                        Şehir: {', '.join(hotspot['cities'])}<br>
                        İlk: {hotspot['first_event']}<br>
                        Son: {hotspot['last_event']}
                        """
                    ).add_to(m)
                    
                    # Yakınlık yarıçapı
                    folium.Circle(
                        location=[hotspot['center_lat'], hotspot['center_lon']],
                        radius=proximity_km * 1000,  # metre
                        color='#EF5350',
                        fill=False,
                        weight=1,
                        opacity=0.3
                    ).add_to(m)
                    
                    # Hotspot içindeki olaylar
                    for event_idx in hotspot['event_ids']:
                        event = reports.loc[event_idx]
                        folium.CircleMarker(
                            location=[event['latitude'], event['longitude']],
                            radius=6,
                            color='#F0B85A',
                            fill=True,
                            fillColor='#F0B85A',
                            fillOpacity=0.8,
                            weight=1
                        ).add_to(m)
                
                st_folium(m, width=None, height=500, key="hotspot_map")
            
            with col_list:
                st.markdown('<div class="panel-header">Hotspot Detayları</div>', unsafe_allow_html=True)
                
                for hotspot in hotspots:
                    # Şiddet dağılımı
                    severity_counts = pd.Series(hotspot['severities']).value_counts()
                    most_common = severity_counts.index[0] if len(severity_counts) > 0 else "—"
                    
                    # Zaman farkı
                    try:
                        first = pd.to_datetime(hotspot['first_event'])
                        last = pd.to_datetime(hotspot['last_event'])
                        days_diff = (last - first).days
                        time_span = f"{days_diff} gün"
                    except:
                        time_span = "—"
                    
                    st.markdown(f"""
                    <div style="
                        background-color: #1D344B;
                        border-left: 4px solid #EF5350;
                        padding: 1rem;
                        border-radius: 6px;
                        margin-bottom: 1rem;
                    ">
                        <div style="font-size: 1.1rem; font-weight: 700; color: #E7EDF4; margin-bottom: 0.75rem;">
                            Hotspot #{hotspot['id']}
                        </div>
                        <div style="font-size: 0.85rem; color: #AFC0D0; line-height: 1.6;">
                            <div style="margin-bottom: 0.4rem;">
                                <span style="font-weight: 600;">Lokasyon:</span> {', '.join(hotspot['cities'])}
                                {f" / {', '.join(hotspot['districts'])}" if hotspot['districts'] else ""}
                            </div>
                            <div style="margin-bottom: 0.4rem;">
                                <span style="font-weight: 600;">Olay Sayısı:</span> {hotspot['event_count']}
                            </div>
                            <div style="margin-bottom: 0.4rem;">
                                <span style="font-weight: 600;">Zaman Aralığı:</span> {time_span}
                            </div>
                            <div style="margin-bottom: 0.4rem;">
                                <span style="font-weight: 600;">Baskın Şiddet:</span> {most_common}
                            </div>
                            {f'''<div style="margin-bottom: 0.4rem;">
                                <span style="font-weight: 600;">Ort. Yağış:</span> {hotspot['avg_rainfall']:.1f} mm
                            </div>''' if hotspot['avg_rainfall'] else ''}
                            <div style="margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid #172A40; font-size: 0.75rem; opacity: 0.8;">
                                İlk: {hotspot['first_event']} · Son: {hotspot['last_event']}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Alt bölüm - Detaylı analiz
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="panel-header">Hotspot Karşılaştırma</div>', unsafe_allow_html=True)
            
            # Hotspot karşılaştırma tablosu
            hotspot_table = []
            for h in hotspots:
                severity_counts = pd.Series(h['severities']).value_counts()
                hotspot_table.append({
                    'ID': f"Hotspot #{h['id']}",
                    'Şehir': ', '.join(h['cities']),
                    'Olay Sayısı': h['event_count'],
                    'İlk Olay': h['first_event'],
                    'Son Olay': h['last_event'],
                    'Ort. Yağış (mm)': f"{h['avg_rainfall']:.1f}" if h['avg_rainfall'] else "—"
                })
            
            df_hotspots = pd.DataFrame(hotspot_table)
            st.dataframe(df_hotspots, use_container_width=True, hide_index=True)

# Raporlar Sayfası
elif st.session_state.current_page == "Raporlar":
    st.markdown("""
    <div class="header-section">
        <h1 class="header-title">📊 Raporlar</h1>
        <p class="header-subtitle">Olay verilerinin analizi, görselleştirmesi ve dışa aktarımı</p>
    </div>
    """, unsafe_allow_html=True)

    reports = get_reports()

    if reports.empty:
        st.markdown("""
        <div style="
            background-color: #172A40;
            border: 1px solid #1D344B;
            border-radius: 8px;
            padding: 3rem;
            text-align: center;
            color: #AFC0D0;
        ">
            <p style="margin: 0; font-size: 1.1rem; font-weight: 600;">Henüz olay kaydı bulunmuyor</p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Rapor oluşturmak için önce yeni bildirim ekleyin</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # ── Tarih sütununu datetime'a çevir ──
        reports["event_date_dt"] = pd.to_datetime(reports["event_date"], errors="coerce")

        # ── Şiddet → Öncelik eşlemesi ──
        severity_priority_map = {
            "Su birikintisi": "Düşük",
            "Yolu etkileyen taşkın": "Orta",
            "Bina / iş yeri etkilenmiş": "Yüksek",
            "Can güvenliği riski bildirildi": "Yüksek"
        }
        reports["oncelik"] = reports["severity"].map(severity_priority_map).fillna("Bilinmiyor")

        # ════════════════════════════════════════
        # FİLTRELEME ALANI
        # ════════════════════════════════════════
        st.markdown('<div class="panel-header">🔍 Filtreler</div>', unsafe_allow_html=True)

        fcol1, fcol2, fcol3, fcol4 = st.columns(4)

        with fcol1:
            city_options = ["Tümü"] + sorted(reports["city"].unique().tolist())
            rpt_city = st.selectbox("Şehir", city_options, key="rpt_city")

        with fcol2:
            severity_options = ["Tümü"] + sorted(reports["severity"].unique().tolist())
            rpt_severity = st.selectbox("Olay Şiddeti", severity_options, key="rpt_severity")

        with fcol3:
            priority_options = ["Tümü"] + sorted(reports["oncelik"].unique().tolist())
            rpt_priority = st.selectbox("Öncelik Seviyesi", priority_options, key="rpt_priority")

        with fcol4:
            valid_dates = reports["event_date_dt"].dropna()
            if not valid_dates.empty:
                min_dt = valid_dates.min().date()
                max_dt = valid_dates.max().date()
            else:
                min_dt = date.today() - timedelta(days=30)
                max_dt = date.today()
            rpt_date_range = st.date_input(
                "Tarih Aralığı",
                value=(min_dt, max_dt),
                min_value=min_dt,
                max_value=max_dt,
                key="rpt_date_range"
            )

        # Filtreleri sıfırla butonu
        if st.button("🔄 Filtreleri Sıfırla", key="rpt_reset_filters"):
            for k in ["rpt_city", "rpt_severity", "rpt_priority", "rpt_date_range"]:
                if k in st.session_state:
                    del st.session_state[k]
            st.rerun()

        # ── Filtreleme uygula ──
        filtered = reports.copy()

        if rpt_city != "Tümü":
            filtered = filtered[filtered["city"] == rpt_city]

        if rpt_severity != "Tümü":
            filtered = filtered[filtered["severity"] == rpt_severity]

        if rpt_priority != "Tümü":
            filtered = filtered[filtered["oncelik"] == rpt_priority]

        if isinstance(rpt_date_range, tuple) and len(rpt_date_range) == 2:
            d_start, d_end = rpt_date_range
            filtered = filtered[
                (filtered["event_date_dt"].dt.date >= d_start) &
                (filtered["event_date_dt"].dt.date <= d_end)
            ]

        st.markdown("<br>", unsafe_allow_html=True)

        # ════════════════════════════════════════
        # GENEL İSTATİSTİK KARTLARI
        # ════════════════════════════════════════
        kc1, kc2, kc3, kc4, kc5 = st.columns(5)

        with kc1:
            st.metric("TOPLAM OLAY", len(filtered))
        with kc2:
            st.metric("ŞEHİR SAYISI", filtered["city"].nunique() if not filtered.empty else 0)
        with kc3:
            if not filtered.empty and filtered["rainfall_mm"].notna().any():
                st.metric("ORT. YAĞIŞ", f"{filtered['rainfall_mm'].dropna().mean():.1f} mm")
            else:
                st.metric("ORT. YAĞIŞ", "— mm")
        with kc4:
            high_count = len(filtered[filtered["oncelik"] == "Yüksek"]) if not filtered.empty else 0
            st.metric("YÜKSEK ÖNCELİK", high_count)
        with kc5:
            if not filtered.empty and filtered["rainfall_mm"].notna().any():
                st.metric("MAKS. YAĞIŞ", f"{filtered['rainfall_mm'].dropna().max():.1f} mm")
            else:
                st.metric("MAKS. YAĞIŞ", "— mm")

        st.markdown("<br>", unsafe_allow_html=True)

        # ════════════════════════════════════════
        # GRAFİKLER
        # ════════════════════════════════════════

        # Plotly ortak layout ayarları
        _plotly_layout = dict(
            plot_bgcolor="#172A40",
            paper_bgcolor="#172A40",
            font=dict(color="#E7EDF4", family="sans-serif", size=11),
            hoverlabel=dict(bgcolor="#1D344B", font_size=11, font_family="sans-serif"),
            margin=dict(l=10, r=10, t=35, b=40),
        )

        if filtered.empty:
            st.warning("Seçili filtrelere uygun kayıt bulunamadı. Grafik oluşturulamıyor.")
        else:
            # ── 1. Şehirlere Göre Olay Dağılımı ──
            # ── 2. Olay Türlerine Göre Dağılım ──
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.markdown('<div class="panel-header">🏙️ Şehirlere Göre Olay Dağılımı</div>', unsafe_allow_html=True)
                city_counts = filtered["city"].value_counts()
                fig_city = go.Figure(data=[
                    go.Bar(
                        x=city_counts.values,
                        y=city_counts.index,
                        orientation="h",
                        marker=dict(color="#20B8AA", line=dict(color="#1A9A8E", width=1)),
                        hovertemplate="<b>%{y}</b><br>Olay Sayısı: %{x}<extra></extra>"
                    )
                ])
                fig_city.update_layout(
                    **_plotly_layout,
                    xaxis=dict(showgrid=True, gridcolor="#1D344B",
                               title=dict(text="Olay Sayısı", font=dict(size=11, color="#AFC0D0")),
                               tickfont=dict(size=10)),
                    yaxis=dict(showgrid=False, title="", tickfont=dict(size=10)),
                    height=350,
                )
                st.plotly_chart(fig_city, use_container_width=True, key="rpt_city_chart")

            with chart_col2:
                st.markdown('<div class="panel-header">📋 Olay Türlerine Göre Dağılım</div>', unsafe_allow_html=True)
                sev_counts = filtered["severity"].value_counts()
                sev_colors = ["#20B8AA", "#F0B85A", "#FF7043", "#EF5350"]
                fig_sev = go.Figure(data=[
                    go.Pie(
                        labels=sev_counts.index,
                        values=sev_counts.values,
                        hole=0.45,
                        marker=dict(colors=sev_colors[:len(sev_counts)],
                                    line=dict(color="#172A40", width=2)),
                        textfont=dict(color="#E7EDF4", family="sans-serif", size=11),
                        hovertemplate="<b>%{label}</b><br>Sayı: %{value}<br>Oran: %{percent}<extra></extra>"
                    )
                ])
                fig_sev.update_layout(
                    **_plotly_layout,
                    showlegend=True,
                    legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05,
                                font=dict(size=10), bgcolor="rgba(0,0,0,0)"),
                    height=350,
                )
                st.plotly_chart(fig_sev, use_container_width=True, key="rpt_severity_chart")

            st.markdown("<br>", unsafe_allow_html=True)

            # ── 3. Zamana Göre Olay Dağılımı ──
            # ── 4. Öncelik Dağılımı ──
            chart_col3, chart_col4 = st.columns(2)

            with chart_col3:
                st.markdown('<div class="panel-header">📅 Zamana Göre Olay Dağılımı</div>', unsafe_allow_html=True)
                valid_dt = filtered.dropna(subset=["event_date_dt"])
                if valid_dt.empty:
                    st.info("Tarih verisi bulunamadığı için bu grafik oluşturulamıyor.")
                else:
                    daily = valid_dt.set_index("event_date_dt").resample("D").size().reset_index(name="Olay Sayısı")
                    daily.rename(columns={"event_date_dt": "Tarih"}, inplace=True)
                    fig_time = go.Figure(data=[
                        go.Scatter(
                            x=daily["Tarih"], y=daily["Olay Sayısı"],
                            mode="lines+markers",
                            line=dict(color="#20B8AA", width=2),
                            marker=dict(color="#20B8AA", size=7),
                            hovertemplate="<b>%{x|%d %b %Y}</b><br>Olay: %{y}<extra></extra>"
                        )
                    ])
                    fig_time.update_layout(
                        **_plotly_layout,
                        xaxis=dict(showgrid=True, gridcolor="#1D344B",
                                   title=dict(text="Tarih", font=dict(size=11, color="#AFC0D0")),
                                   tickfont=dict(size=10)),
                        yaxis=dict(showgrid=True, gridcolor="#1D344B",
                                   title=dict(text="Olay Sayısı", font=dict(size=11, color="#AFC0D0")),
                                   tickfont=dict(size=10), dtick=1),
                        height=350,
                    )
                    st.plotly_chart(fig_time, use_container_width=True, key="rpt_time_chart")

            with chart_col4:
                st.markdown('<div class="panel-header">⚡ Öncelik Dağılımı</div>', unsafe_allow_html=True)
                pri_counts = filtered["oncelik"].value_counts()
                pri_color_map = {"Düşük": "#20B8AA", "Orta": "#F0B85A", "Yüksek": "#EF5350", "Bilinmiyor": "#AFC0D0"}
                fig_pri = go.Figure(data=[
                    go.Bar(
                        x=pri_counts.index,
                        y=pri_counts.values,
                        marker=dict(color=[pri_color_map.get(p, "#20B8AA") for p in pri_counts.index],
                                    line=dict(color="#172A40", width=1)),
                        hovertemplate="<b>%{x}</b><br>Olay Sayısı: %{y}<extra></extra>"
                    )
                ])
                fig_pri.update_layout(
                    **_plotly_layout,
                    xaxis=dict(showgrid=False, title="", tickfont=dict(size=11)),
                    yaxis=dict(showgrid=True, gridcolor="#1D344B",
                               title=dict(text="Olay Sayısı", font=dict(size=11, color="#AFC0D0")),
                               tickfont=dict(size=10), dtick=1),
                    height=350,
                )
                st.plotly_chart(fig_pri, use_container_width=True, key="rpt_priority_chart")

            st.markdown("<br>", unsafe_allow_html=True)

            # ── 5. Şiddet Dağılımı ──
            st.markdown('<div class="panel-header">🔥 Şiddet Seviyesine Göre Dağılım</div>', unsafe_allow_html=True)
            sev_detail = filtered["severity"].value_counts().reset_index()
            sev_detail.columns = ["Şiddet", "Sayı"]
            sev_bar_colors = {
                "Su birikintisi": "#20B8AA",
                "Yolu etkileyen taşkın": "#F0B85A",
                "Bina / iş yeri etkilenmiş": "#FF7043",
                "Can güvenliği riski bildirildi": "#EF5350"
            }
            fig_sev_bar = go.Figure(data=[
                go.Bar(
                    x=sev_detail["Şiddet"],
                    y=sev_detail["Sayı"],
                    marker=dict(
                        color=[sev_bar_colors.get(s, "#20B8AA") for s in sev_detail["Şiddet"]],
                        line=dict(color="#172A40", width=1)
                    ),
                    hovertemplate="<b>%{x}</b><br>Olay Sayısı: %{y}<extra></extra>"
                )
            ])
            fig_sev_bar.update_layout(
                **_plotly_layout,
                xaxis=dict(showgrid=False, title="", tickfont=dict(size=10)),
                yaxis=dict(showgrid=True, gridcolor="#1D344B",
                           title=dict(text="Olay Sayısı", font=dict(size=11, color="#AFC0D0")),
                           tickfont=dict(size=10), dtick=1),
                height=320,
            )
            st.plotly_chart(fig_sev_bar, use_container_width=True, key="rpt_sev_bar_chart")

        st.markdown("<br>", unsafe_allow_html=True)

        # ════════════════════════════════════════
        # VERİ TABLOSU
        # ════════════════════════════════════════
        st.markdown('<div class="panel-header">📄 Filtrelenmiş Olay Listesi</div>', unsafe_allow_html=True)

        if filtered.empty:
            st.info("Seçili filtrelere uygun kayıt bulunamadı.")
        else:
            display_cols = ["id", "city", "district", "severity", "event_date", "rainfall_mm", "description", "oncelik"]
            available_cols = [c for c in display_cols if c in filtered.columns]
            display_df = filtered[available_cols].copy()
            rename_map = {
                "id": "ID",
                "city": "Şehir",
                "district": "İlçe",
                "severity": "Şiddet",
                "event_date": "Tarih",
                "rainfall_mm": "Yağış (mm)",
                "description": "Açıklama",
                "oncelik": "Öncelik"
            }
            display_df = display_df.rename(columns={k: v for k, v in rename_map.items() if k in available_cols})
            st.dataframe(display_df, use_container_width=True, hide_index=True, height=400)

        st.markdown("<br>", unsafe_allow_html=True)

        # ════════════════════════════════════════
        # CSV DIŞA AKTARMA
        # ════════════════════════════════════════
        st.markdown('<div class="panel-header">📥 Dışa Aktarma</div>', unsafe_allow_html=True)

        exp_col1, exp_col2 = st.columns(2)

        with exp_col1:
            if filtered.empty:
                st.info("İndirilecek veri bulunamadı.")
            else:
                csv_cols = ["id", "city", "district", "severity", "event_date", "rainfall_mm", "description", "oncelik"]
                csv_available = [c for c in csv_cols if c in filtered.columns]
                csv_df = filtered[csv_available].copy()
                csv_rename = {
                    "id": "ID", "city": "Şehir", "district": "İlçe",
                    "severity": "Şiddet", "event_date": "Tarih",
                    "rainfall_mm": "Yağış (mm)", "description": "Açıklama",
                    "oncelik": "Öncelik"
                }
                csv_df = csv_df.rename(columns={k: v for k, v in csv_rename.items() if k in csv_available})
                csv_data = "\ufeff" + csv_df.to_csv(index=False, encoding="utf-8")
                st.download_button(
                    label="📥 CSV İndir",
                    data=csv_data.encode("utf-8"),
                    file_name="RainMemory_Raporu.csv",
                    mime="text/csv",
                    key="rpt_csv_download",
                    use_container_width=True
                )

        # ════════════════════════════════════════
        # PDF RAPOR OLUŞTURMA
        # ════════════════════════════════════════
        with exp_col2:
            if filtered.empty:
                st.info("PDF oluşturmak için veri bulunamadı.")
            else:
                if st.button("📄 PDF Rapor Oluştur", key="rpt_pdf_generate", use_container_width=True):
                    try:
                        from fpdf import FPDF
                        import os

                        class RainMemoryPDF(FPDF):
                            def header(self):
                                self.set_font("DejaVu", "B", 14)
                                self.set_text_color(32, 184, 170)
                                self.cell(0, 10, "RainMemory", new_x="LMARGIN", new_y="NEXT", align="C")
                                self.set_font("DejaVu", "", 9)
                                self.set_text_color(175, 192, 208)
                                self.cell(0, 5, "Urban Intelligence Platform - Olay Raporu", new_x="LMARGIN", new_y="NEXT", align="C")
                                self.ln(3)
                                self.set_draw_color(29, 52, 75)
                                self.line(10, self.get_y(), 200, self.get_y())
                                self.ln(5)

                            def footer(self):
                                self.set_y(-15)
                                self.set_font("DejaVu", "", 8)
                                self.set_text_color(175, 192, 208)
                                self.cell(0, 10, f"Sayfa {self.page_no()}/{{nb}}", align="C")

                        # Font dosyasını bul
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

                        # DejaVuSans fallback
                        if font_path is None:
                            try:
                                import fpdf
                                fpdf_dir = os.path.dirname(fpdf.__file__)
                                dejavu = os.path.join(fpdf_dir, "font", "DejaVuSans.ttf")
                                if os.path.exists(dejavu):
                                    font_path = dejavu
                            except Exception:
                                pass

                        if font_path is None:
                            st.error("Türkçe karakter destekleyen font dosyası bulunamadı.")
                        else:
                            pdf = RainMemoryPDF()
                            pdf.alias_nb_pages()
                            pdf.set_auto_page_break(auto=True, margin=20)

                            # Font ekle – bold aynı dosyadan
                            pdf.add_font("DejaVu", "", font_path)
                            pdf.add_font("DejaVu", "B", font_path)

                            pdf.add_page()

                            # ── 1. Rapor Başlığı ──
                            pdf.set_font("DejaVu", "B", 16)
                            pdf.set_text_color(231, 237, 244)
                            pdf.cell(0, 12, "RainMemory Olay Raporu", new_x="LMARGIN", new_y="NEXT", align="C")
                            pdf.ln(2)

                            # ── 2. Tarih ──
                            pdf.set_font("DejaVu", "", 10)
                            pdf.set_text_color(175, 192, 208)
                            pdf.cell(0, 7, f"Rapor Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}", new_x="LMARGIN", new_y="NEXT", align="C")
                            pdf.ln(5)

                            # ── 3. Uygulanan Filtreler ──
                            pdf.set_font("DejaVu", "B", 11)
                            pdf.set_text_color(32, 184, 170)
                            pdf.cell(0, 8, "Uygulanan Filtreler", new_x="LMARGIN", new_y="NEXT")
                            pdf.set_font("DejaVu", "", 9)
                            pdf.set_text_color(100, 100, 100)

                            filter_lines = []
                            filter_lines.append(f"Sehir: {rpt_city}")
                            filter_lines.append(f"Olay Siddeti: {rpt_severity}")
                            filter_lines.append(f"Oncelik: {rpt_priority}")
                            if isinstance(rpt_date_range, tuple) and len(rpt_date_range) == 2:
                                filter_lines.append(f"Tarih: {rpt_date_range[0].strftime('%d.%m.%Y')} - {rpt_date_range[1].strftime('%d.%m.%Y')}")

                            for fl in filter_lines:
                                pdf.cell(0, 6, f"  - {fl}", new_x="LMARGIN", new_y="NEXT")
                            pdf.ln(5)

                            # ── 4. Genel İstatistikler ──
                            pdf.set_font("DejaVu", "B", 11)
                            pdf.set_text_color(32, 184, 170)
                            pdf.cell(0, 8, "Genel Istatistikler", new_x="LMARGIN", new_y="NEXT")
                            pdf.set_font("DejaVu", "", 9)
                            pdf.set_text_color(80, 80, 80)

                            stats_lines = [
                                f"Toplam Olay: {len(filtered)}",
                                f"Sehir Sayisi: {filtered['city'].nunique()}",
                            ]
                            if filtered["rainfall_mm"].notna().any():
                                stats_lines.append(f"Ortalama Yagis: {filtered['rainfall_mm'].dropna().mean():.1f} mm")
                                stats_lines.append(f"Maksimum Yagis: {filtered['rainfall_mm'].dropna().max():.1f} mm")
                            stats_lines.append(f"Yuksek Oncelikli Olay: {len(filtered[filtered['oncelik'] == 'Yüksek'])}")

                            for sl in stats_lines:
                                pdf.cell(0, 6, f"  - {sl}", new_x="LMARGIN", new_y="NEXT")
                            pdf.ln(5)

                            # ── 5. Şehirlere Göre Dağılım ──
                            pdf.set_font("DejaVu", "B", 11)
                            pdf.set_text_color(32, 184, 170)
                            pdf.cell(0, 8, "Sehirlere Gore Olay Dagilimi", new_x="LMARGIN", new_y="NEXT")
                            pdf.set_font("DejaVu", "", 9)
                            pdf.set_text_color(80, 80, 80)

                            city_dist = filtered["city"].value_counts()
                            for city_name, cnt in city_dist.items():
                                pct = cnt / len(filtered) * 100
                                pdf.cell(0, 6, f"  {city_name}: {cnt} olay ({pct:.1f}%)", new_x="LMARGIN", new_y="NEXT")
                            pdf.ln(5)

                            # ── 6. Olay Türlerine Göre Dağılım ──
                            pdf.set_font("DejaVu", "B", 11)
                            pdf.set_text_color(32, 184, 170)
                            pdf.cell(0, 8, "Olay Turlerine Gore Dagilim", new_x="LMARGIN", new_y="NEXT")
                            pdf.set_font("DejaVu", "", 9)
                            pdf.set_text_color(80, 80, 80)

                            sev_dist = filtered["severity"].value_counts()
                            for sev_name, cnt in sev_dist.items():
                                pct = cnt / len(filtered) * 100
                                pdf.cell(0, 6, f"  {sev_name}: {cnt} olay ({pct:.1f}%)", new_x="LMARGIN", new_y="NEXT")
                            pdf.ln(5)

                            # ── 7. Tarihsel Dağılım ──
                            valid_dt_pdf = filtered.dropna(subset=["event_date_dt"])
                            if not valid_dt_pdf.empty:
                                pdf.set_font("DejaVu", "B", 11)
                                pdf.set_text_color(32, 184, 170)
                                pdf.cell(0, 8, "Tarihsel Dagilim", new_x="LMARGIN", new_y="NEXT")
                                pdf.set_font("DejaVu", "", 9)
                                pdf.set_text_color(80, 80, 80)

                                daily_pdf = valid_dt_pdf.set_index("event_date_dt").resample("D").size()
                                daily_pdf = daily_pdf[daily_pdf > 0]
                                for dt_val, cnt in daily_pdf.items():
                                    pdf.cell(0, 6, f"  {dt_val.strftime('%d.%m.%Y')}: {cnt} olay", new_x="LMARGIN", new_y="NEXT")
                                pdf.ln(5)

                            # ── 8. Öncelik Dağılımı ──
                            pdf.set_font("DejaVu", "B", 11)
                            pdf.set_text_color(32, 184, 170)
                            pdf.cell(0, 8, "Oncelik Dagilimi", new_x="LMARGIN", new_y="NEXT")
                            pdf.set_font("DejaVu", "", 9)
                            pdf.set_text_color(80, 80, 80)

                            pri_dist = filtered["oncelik"].value_counts()
                            for pri_name, cnt in pri_dist.items():
                                pct = cnt / len(filtered) * 100
                                pdf.cell(0, 6, f"  {pri_name}: {cnt} olay ({pct:.1f}%)", new_x="LMARGIN", new_y="NEXT")
                            pdf.ln(5)

                            # ── 9. Detay Tablosu ──
                            pdf.set_font("DejaVu", "B", 11)
                            pdf.set_text_color(32, 184, 170)
                            pdf.cell(0, 8, "Olay Detay Tablosu", new_x="LMARGIN", new_y="NEXT")
                            pdf.ln(2)

                            # Tablo başlıkları
                            table_headers = ["ID", "Sehir", "Ilce", "Siddet", "Tarih", "Yagis", "Oncelik"]
                            col_widths = [12, 28, 28, 42, 24, 20, 22]

                            pdf.set_font("DejaVu", "B", 8)
                            pdf.set_fill_color(23, 42, 64)
                            pdf.set_text_color(231, 237, 244)
                            for i, header in enumerate(table_headers):
                                pdf.cell(col_widths[i], 7, header, border=1, fill=True, align="C")
                            pdf.ln()

                            # Tablo verileri
                            pdf.set_font("DejaVu", "", 7)
                            pdf.set_text_color(80, 80, 80)
                            for _, row in filtered.iterrows():
                                # Sayfa sonu kontrolü
                                if pdf.get_y() > 260:
                                    pdf.add_page()
                                    # Başlıkları tekrarla
                                    pdf.set_font("DejaVu", "B", 8)
                                    pdf.set_fill_color(23, 42, 64)
                                    pdf.set_text_color(231, 237, 244)
                                    for i, header in enumerate(table_headers):
                                        pdf.cell(col_widths[i], 7, header, border=1, fill=True, align="C")
                                    pdf.ln()
                                    pdf.set_font("DejaVu", "", 7)
                                    pdf.set_text_color(80, 80, 80)

                                row_data = [
                                    str(row.get("id", "")),
                                    str(row.get("city", "")),
                                    str(row.get("district", "") or "-"),
                                    str(row.get("severity", ""))[:22],
                                    str(row.get("event_date", "")),
                                    f"{row['rainfall_mm']:.1f}" if pd.notna(row.get("rainfall_mm")) else "-",
                                    str(row.get("oncelik", ""))
                                ]
                                for i, val in enumerate(row_data):
                                    pdf.cell(col_widths[i], 6, val, border=1, align="C")
                                pdf.ln()

                            # PDF binary çıktı
                            pdf_bytes = pdf.output()
                            st.download_button(
                                label="📄 PDF İndir",
                                data=bytes(pdf_bytes),
                                file_name="RainMemory_Raporu.pdf",
                                mime="application/pdf",
                                key="rpt_pdf_download",
                                use_container_width=True
                            )
                            st.success("PDF rapor başarıyla oluşturuldu! Yukarıdaki butona tıklayarak indirebilirsiniz.")

                    except ImportError:
                        st.error("PDF oluşturmak için 'fpdf2' paketi gerekli. Lütfen terminalde çalıştırın: pip install fpdf2")
                    except Exception as e:
                        st.error(f"PDF oluşturulurken hata meydana geldi: {str(e)}")

# İyileştirme Takibi modülü
elif st.session_state.current_page == "İyileştirme Takibi":
    iyilestirme_takibi_sayfasi()

# Diğer sayfalar - placeholder
else:
    st.markdown(f"""
    <div class="header-section">
        <h1 class="header-title">{st.session_state.current_page}</h1>
        <p class="header-subtitle">Bu sayfa yakında aktif olacak</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.info(f"{st.session_state.current_page} modülü geliştirilme aşamasında.")
