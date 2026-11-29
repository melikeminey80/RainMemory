"""
RainMemory - İyileştirme Takibi modülü
--------------------------------------
Projenin mevcut database.py fonksiyonlarını ve improvement_actions
tablosunu kullanır. Yeni tablo oluşturmaz, flood_reports'a yazmaz.

Kullanım (app.py içinde):

    from iyilestirme_takibi import iyilestirme_takibi_sayfasi

    elif st.session_state.current_page == "İyileştirme Takibi":
        iyilestirme_takibi_sayfasi()
"""

import html
from datetime import date, timedelta

import folium
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from database import (
    add_improvement_action,
    get_improvement_actions,
    get_reports,
    update_improvement_action,
)

# Veritabanında saklanan durum değerleri -> ekranda görünen Türkçe karşılıkları
DURUM_ETIKET = {
    "planned": "Planlandı",
    "in_progress": "Devam Ediyor",
    "completed": "Tamamlandı",
}
DURUM_SIMGE = {"planned": "🟠", "in_progress": "🔵", "completed": "🟢"}
DURUM_RENK = {"planned": "#F0B85A", "in_progress": "#3498db", "completed": "#2ecc71"}
DURUM_IKON = {"planned": "orange", "in_progress": "blue", "completed": "green"}

TURLER = [
    "Mazgal temizliği",
    "Alt yapı onarımı",
    "Yeni drenaj hattı",
    "Yağmur suyu depolama (yeşil altyapı)",
    "Geçirgen zemin / yeşil alan",
    "Diğer",
]

VARSAYILAN_MIN_GUN = 7  # çalışmadan bu kadar gün geçmeden etki analizi yapılmaz (ekrandan değiştirilebilir)
KISA_DONEM_GUN = 30  # sonrası dönem bundan kısaysa sonuç "kısa dönem" uyarısıyla gösterilir

KOLONLAR = [
    "id", "hotspot_id", "location_name", "latitude", "longitude", "action_type",
    "action_date", "description", "cost_estimate", "before_event_count",
    "after_event_count", "success_rate", "status", "created_at", "updated_at",
]


# ---------------------------------------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------------------------------------
def bos_mu(deger) -> bool:
    return deger is None or (isinstance(deger, float) and np.isnan(deger)) or deger == ""


def temiz(metin) -> str:
    """Popup gibi HTML içeren yerlerde kullanıcı metnini güvenli hale getirir."""
    return "" if bos_mu(metin) else html.escape(str(metin))


def mesafe_km(lat1, lon1, lat2, lon2):
    """Haversine formülü: iki nokta arası mesafe (km). numpy dizileriyle çalışır."""
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lon2) - np.radians(lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def bolgeleri_hazirla(reports: pd.DataFrame) -> pd.DataFrame:
    """Taşkın bildirimlerini il/ilçe bazında gruplar, ortalama koordinat ve olay sayısı çıkarır."""
    if reports.empty:
        return pd.DataFrame(columns=["city", "district", "latitude", "longitude", "olay_sayisi"])
    df = reports.copy()
    df["district"] = df["district"].fillna("")
    return (
        df.groupby(["city", "district"], as_index=False)
        .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"), olay_sayisi=("id", "count"))
        .sort_values("olay_sayisi", ascending=False)
    )


def etki_hesapla(
    reports: pd.DataFrame, satir: pd.Series, yaricap_km: float, pencere_gun: int, min_gun: int
) -> dict | None:
    """
    Çalışma noktasının yarıçapındaki olay sıklığını (olay / 30 gün), çalışmadan önceki
    ve sonraki dönem için karşılaştırır. Yalnızca tamamlanmış çalışmalar için hesaplanır.
    """
    if satir["status"] != "completed" or reports.empty:
        return None

    tarih = pd.to_datetime(reports["event_date"], errors="coerce")
    uzaklik = pd.Series(
        mesafe_km(satir["latitude"], satir["longitude"], reports["latitude"], reports["longitude"]),
        index=reports.index,
    )
    yakin = tarih[(uzaklik <= yaricap_km) & tarih.notna()]

    eylem = pd.Timestamp(satir["action_date"])
    gecen = (pd.Timestamp(date.today()) - eylem).days
    if gecen < min_gun:
        return {"yeterli": False, "kalan": min_gun - max(gecen, 0)}

    sonra_gun = min(gecen, pencere_gun)
    once = yakin[(yakin >= eylem - timedelta(days=pencere_gun)) & (yakin < eylem)]
    sonra = yakin[(yakin >= eylem) & (yakin <= eylem + timedelta(days=sonra_gun))]

    once_oran = len(once) / pencere_gun * 30
    sonra_oran = len(sonra) / sonra_gun * 30
    azalma = None if once_oran == 0 else round((once_oran - sonra_oran) / once_oran * 100, 1)
    return {
        "yeterli": True,
        "kisa": sonra_gun < KISA_DONEM_GUN,  # sonrası dönem kısa, sonuç güvenilir değil
        "once_sayi": len(once),
        "sonra_sayi": len(sonra),
        "once_oran": round(once_oran, 2),
        "sonra_oran": round(sonra_oran, 2),
        "azalma": azalma,  # % olarak, pozitif = olaylar azaldı
    }


def azalma_metni(azalma) -> str:
    if azalma is None:
        return "—"
    return f"%{azalma:.0f} azalma" if azalma >= 0 else f"%{abs(azalma):.0f} artış"


def etki_alanlari(sonuc: dict | None) -> dict:
    """Etki sonucunu improvement_actions kolonlarına çevirir."""
    if sonuc and sonuc.get("yeterli"):
        return {
            "before_event_count": sonuc["once_sayi"],
            "after_event_count": sonuc["sonra_sayi"],
            "success_rate": sonuc["azalma"],
        }
    return {"before_event_count": None, "after_event_count": None, "success_rate": None}


# ---------------------------------------------------------------
# Arayüz parçaları
# ---------------------------------------------------------------
def baslik_goster() -> None:
    # app.py içindeki diğer sayfalarla aynı başlık stilini kullanır
    st.markdown(
        """
        <div class="header-section">
            <h1 class="header-title">İyileştirme Takibi</h1>
            <p class="header-subtitle">Sorunlu bölgelerde yapılan çalışmaların izlenmesi ve etki analizi</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def ozet_metrikleri(df: pd.DataFrame, etkiler: dict) -> None:
    toplam = len(df)
    planli = int((df["status"] == "planned").sum())
    devam = int((df["status"] == "in_progress").sum())
    biten = int((df["status"] == "completed").sum())

    azalmalar = [e["azalma"] for e in etkiler.values() if e and e.get("yeterli") and e.get("azalma") is not None]
    ortalama = azalma_metni(float(np.mean(azalmalar))) if azalmalar else "—"

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("TOPLAM ÇALIŞMA", toplam)
    c2.metric("PLANLANAN", planli)
    c3.metric("DEVAM EDEN", devam)
    c4.metric("TAMAMLANAN", biten)
    c5.metric(
        "ORT. DEĞİŞİM",
        ortalama,
        help="Tamamlanan çalışmalarda, çalışma sonrası olay sıklığındaki ortalama azalma",
    )

    maliyet = pd.to_numeric(df["cost_estimate"], errors="coerce").sum()
    if maliyet > 0:
        st.caption(f"Toplam tahmini maliyet: {maliyet:,.0f} ₺".replace(",", "."))


def yeni_calisma_formu(
    bolgeler: pd.DataFrame, reports: pd.DataFrame, yaricap: float, pencere: int, min_gun: int
) -> None:
    with st.expander("➕ Yeni İyileştirme Çalışması Ekle"):
        if bolgeler.empty:
            st.warning("Önce 'Yeni Bildirim' sayfasından en az bir olay kaydedilmeli.")
            return

        secenekler = {
            f"{r.city} / {r.district or '-'}  ({r.olay_sayisi} olay)": r
            for r in bolgeler.itertuples()
        }
        with st.form("yeni_iyilestirme", clear_on_submit=True):
            c1, c2 = st.columns(2)
            bolge_etiket = c1.selectbox("Bölge (olay sayısına göre sıralı)", list(secenekler))
            tur = c2.selectbox("Çalışma Türü", TURLER)
            aciklama = st.text_area("Açıklama")
            c3, c4, c5 = st.columns(3)
            tarih = c3.date_input(
                "Çalışma Tarihi",
                value=date.today(),
                help=f"Etki analizi için çalışma tarihinin en az {min_gun} gün öncesinde olması gerekir",
            )
            maliyet = c4.number_input("Tahmini Maliyet (₺)", min_value=0.0, value=0.0, step=1000.0)
            durum = c5.selectbox(
                "Durum",
                list(DURUM_ETIKET),
                format_func=lambda d: DURUM_ETIKET[d],
            )
            gonder = st.form_submit_button("Kaydet")

        if gonder:
            bolge = secenekler[bolge_etiket]
            konum_adi = f"{bolge.city} / {bolge.district}" if bolge.district else bolge.city
            veri = {
                "location_name": konum_adi,
                "latitude": float(bolge.latitude),
                "longitude": float(bolge.longitude),
                "action_type": tur,
                "action_date": str(tarih),
                "description": aciklama.strip() or None,
                "cost_estimate": float(maliyet) if maliyet > 0 else None,
                "status": durum,
            }
            if durum == "completed":
                satir = pd.Series(
                    {"status": "completed", "latitude": veri["latitude"],
                     "longitude": veri["longitude"], "action_date": veri["action_date"]}
                )
                veri.update(etki_alanlari(etki_hesapla(reports, satir, yaricap, pencere, min_gun)))
            add_improvement_action(veri)
            st.success("İyileştirme çalışması eklendi.")
            st.rerun()


def popup_html(satir: pd.Series, etki: dict | None) -> str:
    metin = (
        f"<b>#{int(satir['id'])} · {temiz(satir['action_type'])}</b><br>"
        f"{temiz(satir['location_name'])}<br>"
        f"Durum: {DURUM_ETIKET.get(satir['status'], temiz(satir['status']))}<br>"
        f"Tarih: {temiz(satir['action_date'])}"
    )
    if etki and etki.get("yeterli"):
        metin += (
            f"<br>Öncesi: {etki['once_oran']} olay/30 gün"
            f"<br>Sonrası: {etki['sonra_oran']} olay/30 gün"
            f"<br><b>{azalma_metni(etki['azalma'])}</b>"
        )
    return metin


def harita_goster(reports: pd.DataFrame, df: pd.DataFrame, etkiler: dict, yaricap: float) -> None:
    """Taşkın bildirimlerini ve iyileştirme çalışmalarını Folium haritasında gösterir."""
    st.markdown('<div class="panel-header">İyileştirme Haritası</div>', unsafe_allow_html=True)

    # Verileri kopyala; veritabanından gelen orijinal DataFrame'leri değiştirme.
    raporlar_harita = reports.copy() if reports is not None else pd.DataFrame()
    calismalar_harita = df.copy() if df is not None else pd.DataFrame()

    # Koordinatlar bazen metin, boş değer veya NaN olarak gelebilir.
    # Önce sayısala çevir, sonra coğrafi aralık dışında kalan kayıtları çıkar.
    def koordinatlari_temizle(veri: pd.DataFrame) -> pd.DataFrame:
        if veri.empty or not {"latitude", "longitude"}.issubset(veri.columns):
            return pd.DataFrame(columns=list(veri.columns) + [
                c for c in ("latitude", "longitude") if c not in veri.columns
            ])
        sonuc = veri.copy()
        sonuc["latitude"] = pd.to_numeric(sonuc["latitude"], errors="coerce")
        sonuc["longitude"] = pd.to_numeric(sonuc["longitude"], errors="coerce")
        sonuc = sonuc.dropna(subset=["latitude", "longitude"])
        sonuc = sonuc[
            sonuc["latitude"].between(-90, 90)
            & sonuc["longitude"].between(-180, 180)
        ]
        return sonuc

    raporlar_harita = koordinatlari_temizle(raporlar_harita)
    calismalar_harita = koordinatlari_temizle(calismalar_harita)

    if raporlar_harita.empty and calismalar_harita.empty:
        st.info("Haritada gösterilecek geçerli konum bilgisi bulunamadı. Kayıtların enlem ve boylam değerlerini kontrol edin.")
        return

    enlemler = []
    boylamlar = []
    if not raporlar_harita.empty:
        enlemler.extend(raporlar_harita["latitude"].astype(float).tolist())
        boylamlar.extend(raporlar_harita["longitude"].astype(float).tolist())
    if not calismalar_harita.empty:
        enlemler.extend(calismalar_harita["latitude"].astype(float).tolist())
        boylamlar.extend(calismalar_harita["longitude"].astype(float).tolist())

    merkez = [float(np.mean(enlemler)), float(np.mean(boylamlar))]
    m = folium.Map(
        location=merkez,
        zoom_start=7,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # Taşkın olayları: kırmızı daireler.
    for r in raporlar_harita.itertuples(index=False):
        sehir = temiz(getattr(r, "city", ""))
        ilce = temiz(getattr(r, "district", ""))
        olay_tarihi = temiz(getattr(r, "event_date", ""))
        siddet = temiz(getattr(r, "severity", ""))
        popup_metni = f"{sehir} / {ilce}<br>{olay_tarihi}<br>{siddet}"

        folium.CircleMarker(
            location=[float(r.latitude), float(r.longitude)],
            radius=5,
            color="#EF5350",
            fill=True,
            fill_color="#EF5350",
            fill_opacity=0.7,
            weight=1,
            popup=folium.Popup(popup_metni, max_width=250),
            tooltip=f"Taşkın bildirimi: {sehir} / {ilce}",
        ).add_to(m)

    # İyileştirme çalışmaları: duruma göre renkli işaret ve etki yarıçapı.
    for _, satir in calismalar_harita.iterrows():
        enlem = float(satir["latitude"])
        boylam = float(satir["longitude"])
        durum = satir.get("status", "planned")
        try:
            etki = etkiler.get(int(satir["id"]))
        except (KeyError, TypeError, ValueError):
            etki = None

        folium.Circle(
            location=[enlem, boylam],
            radius=max(float(yaricap), 0) * 1000,
            color=DURUM_RENK.get(durum, "#999999"),
            fill=True,
            fill_color=DURUM_RENK.get(durum, "#999999"),
            fill_opacity=0.08,
            weight=2,
            opacity=0.7,
            tooltip=f"Etki alanı: {temiz(satir.get('location_name', ''))}",
        ).add_to(m)

        folium.Marker(
            location=[enlem, boylam],
            icon=folium.Icon(
                color=DURUM_IKON.get(durum, "gray"),
                icon="wrench",
                prefix="fa",
            ),
            popup=folium.Popup(popup_html(satir, etki), max_width=280),
            tooltip=f"{temiz(satir.get('location_name', 'İyileştirme çalışması'))} - "
                    f"{DURUM_ETIKET.get(durum, durum)}",
        ).add_to(m)

    # Bütün geçerli noktaları harita alanına sığdır.
    if len(enlemler) > 1 and (
        min(enlemler) != max(enlemler) or min(boylamlar) != max(boylamlar)
    ):
        m.fit_bounds(
            [[min(enlemler), min(boylamlar)], [max(enlemler), max(boylamlar)]],
            padding=(30, 30),
        )
    else:
        m.location = merkez
        m.options["zoom"] = 12

    # Harita bileşeninin Streamlit içinde yeniden çizilmesini sağlayan sabit anahtar.
    st_folium(
        m,
        width=None,
        height=500,
        key="iyilestirme_haritasi",
        returned_objects=[],
    )
    st.caption(
        "🔴 Taşkın olayı · 🟠 Planlanan · 🔵 Devam eden · 🟢 Tamamlanan "
        "(renkli çember = etki yarıçapı)"
    )


def karsilastirma_grafigi(satirlar: list) -> None:
    fig = go.Figure()
    etiketler = [s["Çalışma"] for s in satirlar]
    fig.add_bar(x=etiketler, y=[s["Öncesi (olay/30 gün)"] for s in satirlar], name="Öncesi", marker_color="#c0392b")
    fig.add_bar(x=etiketler, y=[s["Sonrası (olay/30 gün)"] for s in satirlar], name="Sonrası", marker_color="#2ecc71")
    fig.update_layout(
        barmode="group",
        yaxis_title="Olay / 30 gün",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#AFC0D0"),
        margin=dict(l=10, r=10, t=10, b=10),
        height=340,
    )
    st.plotly_chart(fig, use_container_width=True)


def karsilastirma_bolumu(df: pd.DataFrame, etkiler: dict, min_gun: int) -> None:
    st.markdown('<div class="panel-header">Önce / Sonra Karşılaştırması</div>', unsafe_allow_html=True)

    biten = df[df["status"] == "completed"]
    if biten.empty:
        st.info(
            "Bu bölüm, tamamlanan çalışmalar için çalışmadan önceki ve sonraki olay sıklığını karşılaştırır. "
            "Görmek için yukarıdan durumu 'Tamamlandı' olan ve tarihi geçmişte kalan bir çalışma ekleyin "
            f"(örnek: 60 gün önce yapılmış mazgal temizliği). Çalışmadan en az {min_gun} gün geçmiş olmalı (bu süreyi yukarıdaki 'Min. Bekleme Süresi' ayarından değiştirebilirsin)."
        )
        return

    satirlar, bekleyenler = [], []
    for _, satir in biten.iterrows():
        e = etkiler.get(int(satir["id"]))
        etiket = f"#{int(satir['id'])} {satir['location_name']}"
        if e and e.get("yeterli"):
            satirlar.append(
                {
                    "Çalışma": etiket,
                    "Tür": satir["action_type"],
                    "Tarih": satir["action_date"],
                    "Öncesi (olay)": e["once_sayi"],
                    "Sonrası (olay)": e["sonra_sayi"],
                    "Öncesi (olay/30 gün)": e["once_oran"],
                    "Sonrası (olay/30 gün)": e["sonra_oran"],
                    "Değişim": azalma_metni(e["azalma"]),
                    "Not": "Kısa dönem, ön fikir" if e["kisa"] else "",
                }
            )
        else:
            kalan = e.get("kalan") if e else None
            bekleyenler.append((etiket, kalan))

    if satirlar:
        karsilastirma_grafigi(satirlar)
        st.dataframe(pd.DataFrame(satirlar), use_container_width=True, hide_index=True)

    for etiket, kalan in bekleyenler:
        if kalan:
            st.info(f"{etiket}: etki analizi için yaklaşık {kalan} gün daha geçmeli.")
        else:
            st.info(f"{etiket}: etki analizi hesaplanamadı.")


def etki_goster(etki: dict | None) -> None:
    if etki is None:
        st.caption("Etki analizi, çalışma 'Tamamlandı' olunca otomatik hesaplanır.")
        return
    if not etki["yeterli"]:
        st.info(f"Etki analizi için yaklaşık {etki['kalan']} gün daha geçmeli.")
        return

    a, b, c = st.columns(3)
    a.metric("Öncesi (olay/30 gün)", etki["once_oran"], help=f"{etki['once_sayi']} olay")
    b.metric("Sonrası (olay/30 gün)", etki["sonra_oran"], help=f"{etki['sonra_sayi']} olay")
    if etki["azalma"] is None:
        c.metric("Değişim", "—", help="Öncesinde olay yok, oran hesaplanamaz")
    else:
        c.metric("Değişim", azalma_metni(etki["azalma"]), delta=f"{etki['azalma']:.0f}%")
    if etki["kisa"]:
        st.caption(f"⚠️ Çalışmadan sonra {KISA_DONEM_GUN} günden az geçti. Sonuç yalnızca ön fikir verir.")


def calisma_karti(
    satir: pd.Series, etki: dict | None, reports: pd.DataFrame, yaricap: float, pencere: int, min_gun: int
) -> None:
    durum = satir["status"]
    baslik = f"{DURUM_SIMGE.get(durum, '⚪')} #{int(satir['id'])} · {satir['location_name']} · {satir['action_type']}"
    with st.expander(baslik):
        aciklama = "" if bos_mu(satir["description"]) else satir["description"]
        st.write(aciklama or "_Açıklama yok_")

        a, b, c = st.columns(3)
        a.write(f"**Tarih:** {satir['action_date']}")
        b.write(f"**Durum:** {DURUM_ETIKET.get(durum, durum)}")
        maliyet = "—" if bos_mu(satir["cost_estimate"]) else f"{float(satir['cost_estimate']):,.0f} ₺".replace(",", ".")
        c.write(f"**Maliyet:** {maliyet}")

        st.markdown("**Etki Analizi**")
        etki_goster(etki)

        u1, u2 = st.columns([2, 1])
        durumlar = list(DURUM_ETIKET)
        yeni_durum = u1.selectbox(
            "Durumu güncelle",
            durumlar,
            index=durumlar.index(durum) if durum in durumlar else 0,
            format_func=lambda d: DURUM_ETIKET[d],
            key=f"durum_{satir['id']}",
        )
        if u2.button("Güncelle", key=f"guncelle_{satir['id']}"):
            guncelleme = {"status": yeni_durum, **etki_alanlari(None)}
            if yeni_durum == "completed":
                gecici = satir.copy()
                gecici["status"] = "completed"
                guncelleme.update(etki_alanlari(etki_hesapla(reports, gecici, yaricap, pencere, min_gun)))
            update_improvement_action(int(satir["id"]), guncelleme)
            st.rerun()


# ---------------------------------------------------------------
# Ana sayfa fonksiyonu
# ---------------------------------------------------------------
def iyilestirme_takibi_sayfasi() -> None:
    baslik_goster()

    reports = get_reports()
    bolgeler = bolgeleri_hazirla(reports)
    df = get_improvement_actions().reindex(columns=KOLONLAR)

    # --- Analiz parametreleri ---
    st.markdown('<div class="panel-header">Analiz Parametreleri</div>', unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    yaricap = p1.slider(
        "Etki Yarıçapı (km)",
        min_value=0.5,
        max_value=10.0,
        value=2.0,
        step=0.5,
        key="iyilestirme_yaricap",
        help="Çalışma noktasının çevresinde bu mesafe içindeki olaylar karşılaştırmaya dahil edilir",
    )
    pencere = p2.slider(
        "Analiz Penceresi (gün)",
        min_value=30,
        max_value=365,
        value=90,
        step=30,
        key="iyilestirme_pencere",
        help="Çalışmadan önce ve sonra kaç güne bakılacağı",
    )
    min_gun = p3.slider(
        "Min. Bekleme Süresi (gün)",
        min_value=3,
        max_value=60,
        value=VARSAYILAN_MIN_GUN,
        step=1,
        key="iyilestirme_min_gun",
        help="Çalışmadan en az bu kadar gün geçmeden etki analizi yapılmaz. "
        "Kısa süre, az olay demektir: {} günden kısa sonuçlar 'kısa dönem' uyarısıyla gösterilir.".format(KISA_DONEM_GUN),
    )

    etkiler = {int(r["id"]): etki_hesapla(reports, r, yaricap, pencere, min_gun) for _, r in df.iterrows()}

    st.markdown("&nbsp;", unsafe_allow_html=True)
    ozet_metrikleri(df, etkiler)

    st.markdown("---")
    yeni_calisma_formu(bolgeler, reports, yaricap, pencere, min_gun)

    st.markdown("&nbsp;", unsafe_allow_html=True)
    harita_goster(reports, df, etkiler, yaricap)

    st.markdown("---")
    karsilastirma_bolumu(df, etkiler, min_gun)

    st.markdown("---")
    st.markdown('<div class="panel-header">Çalışma Listesi</div>', unsafe_allow_html=True)
    if df.empty:
        st.info("Henüz iyileştirme çalışması yok. Yukarıdan yeni bir tane ekleyin.")
    else:
        secili = st.multiselect(
            "Duruma göre filtrele",
            list(DURUM_ETIKET),
            default=list(DURUM_ETIKET),
            format_func=lambda d: DURUM_ETIKET[d],
        )
        filtreli = df[df["status"].isin(secili)]
        st.caption(f"{len(filtreli)} çalışma gösteriliyor")
        for _, satir in filtreli.iterrows():
            calisma_karti(satir, etkiler.get(int(satir["id"])), reports, yaricap, pencere, min_gun)

    st.caption(
        "⚠️ Etki analizi karar destek amaçlıdır. Yağışsız bir dönem de olay sayısını "
        "düşürebileceği için sonuçlar tek başına kesin kanıt sayılmamalıdır."
    )
