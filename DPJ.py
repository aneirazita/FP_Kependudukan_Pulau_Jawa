"""
Dashboard Interaktif - Transisi Struktur Gender & Peta Penduduk Pulau Jawa (2020–2026)

Cara menjalankan:
    pip install streamlit pandas numpy scipy scikit-learn plotly openpyxl
    streamlit run DPJ.py
"""
import io
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import LabelEncoder, StandardScaler

# ----------------------------------------------------------------------------------
# KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------------
st.set_page_config(
    page_title="Demografi Pulau Jawa 2020–2026",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_FILES = [
    Path(__file__).parent / "Penduduk_Laki_Perempuan_Pulau_Jawa_2020_2026.xlsx",
    Path(__file__).parent / "Gabungan_Total_Penduduk_Laki_Perempuan_Pulau_Jawa_2020_2026.xlsx",
    Path(__file__).parent / "Gabungan_Total_Penduduk_Laki_Perempuan_2020_2026-v2.xlsx",
]

# Palet Warna Modern & Kontras Tinggi
INK = "#0F172A"
MUTED = "#64748B"
PINK = "#F43F5E"      # Perempuan (Coral Rose)
BLUE = "#2563EB"      # Laki-laki (Electric Blue)
EMERALD = "#10B981"   # Aksen Positif / Seimbang
AMBER = "#F59E0B"     # Sorotan Target

WARNA_PROV = {
    "DKI JAKARTA": "#2563EB",
    "JAWA BARAT": "#10B981",
    "JAWA TENGAH": "#8B5CF6",
    "D I YOGYAKARTA": "#F43F5E",
    "JAWA TIMUR": "#F59E0B",
    "BANTEN": "#06B6D4",
}

KOORD_JAWA = {
    "Kep. Seribu": (-5.7985, 106.5071),
    "Kota Jakarta Selatan": (-6.2615, 106.8106),
    "Kota Jakarta Timur": (-6.2250, 106.9004),
    "Kota Jakarta Pusat": (-6.1805, 106.8284),
    "Kota Jakarta Barat": (-6.1674, 106.7637),
    "Kota Jakarta Utara": (-6.1384, 106.8639),
    "Pandeglang": (-6.3148, 106.1038),
    "Lebak": (-6.5644, 106.2522),
    "Tangerang": (-6.1783, 106.6319),
    "Serang": (-6.1200, 106.1503),
    "Kota Tangerang": (-6.1702, 106.6403),
    "Kota Cilegon": (-6.0025, 106.0112),
    "Kota Serang": (-6.1104, 106.1640),
    "Kota Tangerang Selatan": (-6.2886, 106.7179),
    "Bogor": (-6.4797, 106.8249),
    "Sukabumi": (-6.9881, 106.5515),
    "Cianjur": (-6.8207, 107.1425),
    "Bandung": (-7.0253, 107.5198),
    "Garut": (-7.2279, 107.9087),
    "Tasikmalaya": (-7.3506, 108.2172),
    "Ciamis": (-7.3321, 108.3493),
    "Kuningan": (-6.9765, 108.4841),
    "Cirebon": (-6.7648, 108.4789),
    "Majalengka": (-6.8364, 108.2279),
    "Sumedang": (-6.8586, 107.9197),
    "Indramayu": (-6.3276, 108.3249),
    "Subang": (-6.5715, 107.7587),
    "Purwakarta": (-6.5569, 107.4433),
    "Karawang": (-6.3227, 107.3376),
    "Bekasi": (-6.3651, 107.1725),
    "Bandung Barat": (-6.8452, 107.5125),
    "Pangandaran": (-7.6844, 108.6492),
    "Kota Bogor": (-6.5971, 106.8060),
    "Kota Sukabumi": (-6.9277, 106.9300),
    "Kota Bandung": (-6.9175, 107.6191),
    "Kota Cirebon": (-6.7320, 108.5523),
    "Kota Bekasi": (-6.2383, 106.9756),
    "Kota Depok": (-6.4025, 106.7942),
    "Kota Cimahi": (-6.8841, 107.5413),
    "Kota Tasikmalaya": (-7.3274, 108.2207),
    "Kota Banjar": (-7.3746, 108.5342),
    "Cilacap": (-7.7188, 109.0159),
    "Banyumas": (-7.4501, 109.1622),
    "Purbalingga": (-7.3908, 109.3636),
    "Banjarnegara": (-7.3996, 109.6967),
    "Kebumen": (-7.6674, 109.6515),
    "Purworejo": (-7.7126, 110.0083),
    "Wonosobo": (-7.3632, 109.9002),
    "Magelang": (-7.5561, 110.2177),
    "Boyolali": (-7.5333, 110.5956),
    "Klaten": (-7.7058, 110.6064),
    "Sukoharjo": (-7.6833, 110.8367),
    "Wonogiri": (-7.8139, 110.9236),
    "Karanganyar": (-7.5961, 110.9508),
    "Sragen": (-7.4278, 111.0222),
    "Grobogan": (-7.0861, 110.9192),
    "Blora": (-6.9697, 111.4186),
    "Rembang": (-6.7086, 111.3417),
    "Pati": (-6.7558, 111.0381),
    "Kudus": (-6.8048, 110.8405),
    "Jepara": (-6.5888, 110.6684),
    "Demak": (-6.8948, 110.6384),
    "Semarang": (-7.1475, 110.4022),
    "Temanggung": (-7.3167, 110.1747),
    "Kendal": (-6.9261, 110.2039),
    "Batang": (-6.9081, 109.7303),
    "Pekalongan": (-7.0256, 109.5900),
    "Pemalang": (-6.8906, 109.3781),
    "Tegal": (-6.9822, 109.1406),
    "Brebes": (-6.8706, 109.0369),
    "Kota Magelang": (-7.4797, 110.2177),
    "Kota Surakarta": (-7.5755, 110.8243),
    "Kota Salatiga": (-7.3305, 110.5084),
    "Kota Semarang": (-6.9667, 110.4167),
    "Kota Pekalongan": (-6.8898, 109.6746),
    "Kota Tegal": (-6.8797, 109.1256),
    "Kulon Progo": (-7.8267, 110.1642),
    "Bantul": (-7.8881, 110.3289),
    "Gunung Kidul": (-7.9667, 110.6025),
    "Sleman": (-7.7156, 110.3556),
    "Kota Yogyakarta": (-7.7956, 110.3695),
    "Pacitan": (-8.1944, 111.1056),
    "Ponorogo": (-7.8650, 111.4694),
    "Trenggalek": (-8.0500, 111.7167),
    "Tulungagung": (-8.0667, 111.9000),
    "Blitar": (-8.1333, 112.2500),
    "Kediri": (-7.8167, 112.0167),
    "Malang": (-8.1333, 112.5667),
    "Lumajang": (-8.1333, 113.2244),
    "Jember": (-8.1845, 113.6681),
    "Banyuwangi": (-8.2192, 114.3692),
    "Bondowoso": (-7.9136, 113.8214),
    "Situbondo": (-7.7061, 114.0094),
    "Probolinggo": (-7.8667, 113.3167),
    "Pasuruan": (-7.7333, 112.8333),
    "Sidoarjo": (-7.4478, 112.7183),
    "Mojokerto": (-7.5500, 112.5000),
    "Jombang": (-7.5458, 112.2331),
    "Nganjuk": (-7.6050, 111.9036),
    "Madiun": (-7.5500, 111.6500),
    "Magetan": (-7.6447, 111.3592),
    "Ngawi": (-7.4044, 111.4461),
    "Bojonegoro": (-7.1502, 111.8817),
    "Tuban": (-6.8978, 112.0650),
    "Lamongan": (-7.1167, 112.4167),
    "Gresik": (-7.1539, 112.6561),
    "Bangkalan": (-7.0456, 112.7350),
    "Sampang": (-7.1872, 113.2394),
    "Pamekasan": (-7.1568, 113.4746),
    "Sumenep": (-7.0083, 113.8597),
    "Kota Kediri": (-7.8480, 112.0178),
    "Kota Blitar": (-8.0983, 112.1681),
    "Kota Malang": (-7.9666, 112.6326),
    "Kota Probolinggo": (-7.7543, 113.2159),
    "Kota Pasuruan": (-7.6453, 112.9075),
    "Kota Mojokerto": (-7.4722, 112.4336),
    "Kota Madiun": (-7.6298, 111.5239),
    "Kota Surabaya": (-7.2575, 112.7521),
    "Kota Batu": (-7.8671, 112.5239),
}

# ----------------------------------------------------------------------------------
# DESAIN VISUAL & TIPOGRAFI MODERN (CLEAN, LEGA, EYE-CATCHING)
# ----------------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #0F172A;
}

.stApp {
    background-color: #F8FAFC;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3.5rem;
    max-width: 1120px;
}

/* Sidebar bersih & modern */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E2E8F0;
}

/* Kartu Mini di Sidebar */
.side-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid var(--c, #F43F5E);
    border-radius: 12px;
    padding: 12px 14px;
    margin-top: 8px;
    font-size: 13px;
    line-height: 1.5;
}
.side-card .stitle {
    font-family: 'Outfit', sans-serif;
    font-weight: 700;
    font-size: 15px;
    color: #0F172A;
}

/* Header Utama */
.banner {
    background: linear-gradient(125deg, #1E1B4B 0%, #312E81 45%, #BE123C 100%);
    padding: 30px 34px;
    border-radius: 22px;
    color: #FFFFFF;
    margin-bottom: 22px;
    box-shadow: 0 14px 32px rgba(30, 27, 75, 0.14);
}
.banner .pill {
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(6px);
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.4px;
    margin-bottom: 10px;
}
.banner h1 {
    font-family: 'Outfit', sans-serif;
    margin: 0;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -0.5px;
    line-height: 1.25;
    color: #FFFFFF;
}
.banner p {
    margin: 10px 0 0;
    color: #E2E8F0;
    font-size: 14.5px;
    max-width: 720px;
    line-height: 1.6;
}

/* Kartu Ringkasan Minimalis */
.stat-card {
    background: #FFFFFF;
    border-radius: 18px;
    padding: 20px 22px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    transition: transform 0.15s ease;
    height: 100%;
}
.stat-card:hover {
    transform: translateY(-2px);
}
.stat-tag {
    display: inline-block;
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    background: var(--bg, #F1F5F9);
    color: var(--fg, #334155);
    margin-bottom: 10px;
}
.stat-num {
    font-family: 'Outfit', sans-serif;
    font-size: 27px;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.15;
}
.stat-desc {
    font-size: 13.5px;
    color: #64748B;
    margin-top: 6px;
    line-height: 1.45;
}

/* Judul Bagian yang Bersih */
.title-section {
    font-family: 'Outfit', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: #0F172A;
    margin: 8px 0 4px;
    letter-spacing: -0.3px;
}
.subtitle-section {
    font-size: 14.5px;
    color: #64748B;
    margin-bottom: 18px;
    line-height: 1.55;
}

/* Callout Singkat & Ramah */
.highlight-box {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 5px solid var(--accent, #F43F5E);
    border-radius: 14px;
    padding: 16px 20px;
    margin: 12px 0 18px;
    font-size: 14.5px;
    color: #334155;
    line-height: 1.6;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
}
.highlight-box strong {
    color: #0F172A;
}

/* Gaya Tab Lebih Modern (selector role= dipakai agar cocok dengan semua versi Streamlit) */
.stTabs [role="tablist"],
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background-color: #FFFFFF;
    padding: 6px;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
}
.stTabs [role="tab"],
.stTabs [data-baseweb="tab"] {
    height: 44px;
    border-radius: 10px;
    padding: 0 20px;
    font-weight: 600;
    font-size: 14px;
    color: #475569;
    overflow: hidden;
}
.stTabs [role="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: #1E1B4B !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
}
/* Garis merah di bawah tab aktif: sembunyikan supaya kotak biru tampil bersih */
.stTabs .react-aria-SelectionIndicator,
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------------
# FUNGSI BANTU
# ----------------------------------------------------------------------------------
def angka(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def stat_card(tag, nilai, desc, bg="#FFF1F2", fg="#E11D48"):
    return (
        f'<div class="stat-card" style="--bg:{bg}; --fg:{fg}">'
        f'<div class="stat-tag">{tag}</div>'
        f'<div class="stat-num">{nilai}</div>'
        f'<div class="stat-desc">{desc}</div>'
        f'</div>'
    )


def nama_prov_rapi(p):
    mapping = {
        "DKI JAKARTA": "DKI Jakarta",
        "JAWA BARAT": "Jawa Barat",
        "JAWA TENGAH": "Jawa Tengah",
        "D I YOGYAKARTA": "DI Yogyakarta",
        "JAWA TIMUR": "Jawa Timur",
        "BANTEN": "Banten",
    }
    return mapping.get(p, p.title())


@st.cache_data(show_spinner="Menyiapkan data Pulau Jawa...")
def muat_data(file_path_str):
    xls = pd.ExcelFile(file_path_str)
    sheet_pilih = "Data Gabungan" if "Data Gabungan" in xls.sheet_names else xls.sheet_names[0]
    df_try = pd.read_excel(xls, sheet_name=sheet_pilih)

    raw = df_try.iloc[:, :4].copy()
    raw.columns = ["Tahun", "Daerah", "L", "P"]
    raw = raw.dropna(subset=["Tahun", "Daerah", "L", "P"]).copy()
    raw["Tahun"] = pd.to_numeric(raw["Tahun"], errors="coerce")
    raw = raw.dropna(subset=["Tahun"]).copy()
    raw["Tahun"] = raw["Tahun"].astype(int)
    raw["Daerah"] = raw["Daerah"].astype(str).str.strip()
    raw = raw[raw["Daerah"].str.upper() != "INDONESIA"].copy()

    raw["is_prov"] = raw["Daerah"].str.upper() == raw["Daerah"]
    if raw["is_prov"].any():
        raw["blok"] = raw.groupby("Tahun")["is_prov"].cumsum()
        nama_prov = raw[raw["is_prov"]].set_index(["Tahun", "blok"])["Daerah"]
        kab = raw[~raw["is_prov"]].copy()
        kab["Provinsi"] = [nama_prov.get((t, b), "PULAU JAWA") for t, b in zip(kab["Tahun"], kab["blok"])]
    else:
        kab = raw.copy()
        kab["Provinsi"] = "PULAU JAWA"

    kab = kab.drop_duplicates(["Tahun", "Daerah"], keep="first").reset_index(drop=True)
    kab["L"] = pd.to_numeric(kab["L"], errors="coerce")
    kab["P"] = pd.to_numeric(kab["P"], errors="coerce")
    kab = kab.dropna(subset=["L", "P"]).copy()

    prov_jawa = {"DKI JAKARTA", "JAWA BARAT", "JAWA TENGAH", "D I YOGYAKARTA", "JAWA TIMUR", "BANTEN"}
    if kab["Provinsi"].isin(prov_jawa).any():
        kab = kab[kab["Provinsi"].isin(prov_jawa)].copy()

    kab["Total"] = kab["L"] + kab["P"]
    kab["Rasio"] = kab["L"] / kab["P"] * 100
    kab["Lat"] = kab["Daerah"].map(lambda d: KOORD_JAWA.get(d, (np.nan, np.nan))[0])
    kab["Lon"] = kab["Daerah"].map(lambda d: KOORD_JAWA.get(d, (np.nan, np.nan))[1])
    return kab


def analisis_daerah(kab_sub):
    thn_min = int(kab_sub["Tahun"].min())
    thn_max = int(kab_sub["Tahun"].max())
    n_thn = max(1, thn_max - thn_min)

    info_daerah = kab_sub.drop_duplicates("Daerah").set_index("Daerah")[["Provinsi", "Lat", "Lon"]]
    wide = kab_sub.pivot(index="Daerah", columns="Tahun", values=["L", "P", "Total", "Rasio"])

    fit = pd.DataFrame(index=wide.index)
    fit["Provinsi"] = info_daerah["Provinsi"]
    fit["Provinsi_Rapi"] = fit["Provinsi"].map(nama_prov_rapi)
    fit["Lat"] = info_daerah["Lat"]
    fit["Lon"] = info_daerah["Lon"]
    fit["L_Akhir"] = wide["L"][thn_max]
    fit["P_Akhir"] = wide["P"][thn_max]
    fit["Penduduk_Akhir"] = wide["Total"][thn_max]
    fit["rasio_awal"] = wide["Rasio"][thn_min]
    fit["rasio_akhir"] = wide["Rasio"][thn_max]
    fit["delta_rasio"] = fit["rasio_akhir"] - fit["rasio_awal"]
    fit["log_total_awal"] = np.log10(wide["Total"][thn_min].clip(lower=1))
    fit["laju_%"] = ((wide["Total"][thn_max] / wide["Total"][thn_min]) ** (1 / n_thn) - 1) * 100
    fit["is_kota"] = fit.index.str.startswith("Kota ").astype(int)
    fit["P_unggul"] = (wide["P"][thn_max] > wide["L"][thn_max]).astype(int)
    fit = fit.dropna(subset=["rasio_awal", "rasio_akhir"])

    if len(fit) >= 6:
        k_opt = min(3, len(fit) // 2)
        X_std = StandardScaler().fit_transform(fit[["rasio_akhir", "delta_rasio", "log_total_awal", "laju_%"]])
        raw_c = KMeans(n_clusters=k_opt, random_state=42, n_init=50).fit_predict(X_std)
        urutan = pd.Series(fit["rasio_akhir"].values).groupby(raw_c).mean().sort_values().index.tolist()
        remap = {old: new for new, old in enumerate(urutan)}
        fit["cluster"] = [remap[c] for c in raw_c]
        nama_c = {
            0: "Tipe 1: Dominan Perempuan (Tumbuh Lambat)",
            1: "Tipe 2: Kota Seimbang (Tumbuh Cepat)",
            2: "Tipe 3: Kabupaten Besar Dominan Laki-laki",
        }
        fit["Tipologi"] = fit["cluster"].map(nama_c).fillna("Kelompok Wilayah")
    else:
        fit["cluster"] = 0
        fit["Tipologi"] = "Wilayah Terpilih"

    gnb, le, acc_gnb, cv_mean = None, None, None, None
    if len(fit) >= 12 and fit["P_unggul"].nunique() == 2 and fit["P_unggul"].value_counts().min() >= 3:
        fitur_clf = ["rasio_awal", "log_total_awal", "laju_%", "is_kota"]
        le = LabelEncoder()
        y = le.fit_transform(fit["P_unggul"].map({1: "Dominan Perempuan", 0: "Dominan Laki-laki"}))
        X_clf = fit[fitur_clf]
        X_tr, X_te, y_tr, y_te = train_test_split(X_clf, y, test_size=0.25, stratify=y, random_state=42)
        gnb = GaussianNB().fit(X_tr, y_tr)
        acc_gnb = accuracy_score(y_te, gnb.predict(X_te))
        n_sp = min(5, int(fit["P_unggul"].value_counts().min()))
        if n_sp >= 3:
            cv_mean = float(cross_val_score(GaussianNB(), X_clf, y, cv=StratifiedKFold(n_sp, shuffle=True, random_state=42)).mean())

    return fit, gnb, le, acc_gnb, cv_mean, thn_min, thn_max


# ----------------------------------------------------------------------------------
# MUAT DATASET OTOMATIS
# ----------------------------------------------------------------------------------
tersedia = [f for f in DEFAULT_FILES if f.exists()]
if not tersedia:
    st.error("File `Penduduk_Laki_Perempuan_Pulau_Jawa_2020_2026.xlsx` tidak ditemukan di folder aplikasi.")
    st.stop()

kab = muat_data(str(tersedia[0]))
daftar_prov = sorted(kab["Provinsi"].unique())
daftar_tahun = sorted(kab["Tahun"].unique(), reverse=True)

# ----------------------------------------------------------------------------------
# MENU BAR SAMPING (SIDEBAR) YANG BERMANFAAT: FILTER, CEK CEPAT DAERAH & UNDUH DATA
# ----------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🧭 Kontrol Wilayah & Tahun")
    pilih_tahun_peta = st.selectbox(
        "Tahun Pengamatan:",
        options=daftar_tahun,
        index=0,
    )
    pilih_prov = st.multiselect(
        "Cakupan Provinsi:",
        options=daftar_prov,
        default=daftar_prov,
        format_func=nama_prov_rapi,
    )
    if not pilih_prov:
        pilih_prov = daftar_prov

    st.markdown("---")
    st.markdown("### 🔍 Cek Cepat Kabupaten/Kota")
    kab_side_all = kab[kab["Provinsi"].isin(pilih_prov)]
    daftar_daerah_side = sorted(kab_side_all["Daerah"].unique())
    daerah_sorot = st.selectbox(
        "Pilih daerah untuk melihat profil:",
        options=["— Pilih Kabupaten/Kota —"] + daftar_daerah_side,
        index=0,
    )

    if daerah_sorot != "— Pilih Kabupaten/Kota —":
        d_sub = kab_side_all[kab_side_all["Daerah"] == daerah_sorot].sort_values("Tahun")
        d_awal_s = d_sub.iloc[0]
        d_akhir_s = d_sub[d_sub["Tahun"] == pilih_tahun_peta].iloc[0]
        is_p_s = d_akhir_s["Rasio"] < 100
        warna_s = PINK if is_p_s else BLUE
        status_s = "Dominan Perempuan" if is_p_s else "Dominan Laki-laki"
        st.markdown(
            f'<div class="side-card" style="--c:{warna_s}">'
            f'<div class="stitle">{daerah_sorot}</div>'
            f'<span style="color:#64748B">{nama_prov_rapi(d_akhir_s["Provinsi"])} • Tahun {pilih_tahun_peta}</span><br><br>'
            f'• <b>Total:</b> {angka(d_akhir_s["Total"], 0)} jiwa<br>'
            f'• <b>Perempuan:</b> {angka(d_akhir_s["P"], 0)} jiwa<br>'
            f'• <b>Laki-laki:</b> {angka(d_akhir_s["L"], 0)} jiwa<br>'
            f'• <b>Rasio:</b> {angka(d_akhir_s["Rasio"], 2)} ({status_s})<br>'
            f'• <b>Perubahan Rasio ({int(d_awal_s["Tahun"])}→{pilih_tahun_peta}):</b> '
            f'{angka(d_akhir_s["Rasio"] - d_awal_s["Rasio"], 2)} poin'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### 📖 Panduan Singkat")
    st.caption(
        "• **Rasio < 100**: Jumlah perempuan lebih banyak daripada laki-laki.\n\n"
        "• **Rasio = 100**: Jumlah perempuan dan laki-laki seimbang.\n\n"
        "• **Rasio > 100**: Jumlah laki-laki lebih banyak."
    )

    csv_unduh = kab[kab["Provinsi"].isin(pilih_prov)].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh Data Terfilter (.CSV)",
        data=csv_unduh,
        file_name=f"Penduduk_Pulau_Jawa_{pilih_tahun_peta}.csv",
        mime="text/csv",
        width="stretch",
    )

# ----------------------------------------------------------------------------------
# FILTER DATA AKTIF & HITUNG METRIK
# ----------------------------------------------------------------------------------
kab_fil = kab[kab["Provinsi"].isin(pilih_prov)].copy()
fit_fil, gnb, le_status, acc_gnb, cv_mean, thn_awal, thn_akhir = analisis_daerah(kab_fil)

ag_tahun = kab_fil.groupby("Tahun")[["L", "P"]].sum()
ag_tahun["Total"] = ag_tahun["L"] + ag_tahun["P"]
ag_tahun["Rasio"] = ag_tahun["L"] / ag_tahun["P"] * 100

d_awal = ag_tahun.loc[thn_awal]
d_akhir = ag_tahun.loc[thn_akhir]
n_thn = max(1, thn_akhir - thn_awal)
laju_l = ((d_akhir["L"] / d_awal["L"]) ** (1 / n_thn) - 1) * 100
laju_p = ((d_akhir["P"] / d_awal["P"]) ** (1 / n_thn) - 1) * 100

reg = stats.linregress(ag_tahun.index.to_numpy(dtype=float), ag_tahun["Rasio"].to_numpy())
tahun_temu = (100 - reg.intercept) / reg.slope if reg.slope < 0 else None

if d_akhir["Rasio"] < 100:
    teks_temu = "Sudah Terjadi"
    sub_temu = f"Perempuan sudah lebih banyak sejak {thn_akhir}"
elif tahun_temu and thn_akhir < tahun_temu <= 2100:
    teks_temu = f"Tahun {int(round(tahun_temu))}"
    sub_temu = f"Perempuan tumbuh lebih cepat ({angka(laju_p, 2)}%/thn)"
else:
    teks_temu = "Belum Terjadi"
    sub_temu = "Rasio masih bertahan di atas 100"

kab_peta = kab_fil[kab_fil["Tahun"] == pilih_tahun_peta].copy()
kab_peta["Provinsi_Rapi"] = kab_peta["Provinsi"].map(nama_prov_rapi)
jml_p_lebih = int((kab_peta["Rasio"] < 100).sum())
tot_daerah = len(kab_peta)

# ----------------------------------------------------------------------------------
# BANNER UTAMA
# ----------------------------------------------------------------------------------
st.markdown(
    """
    <div class="banner">
        <div class="pill">📊 ANALISIS KEPENDUDUKAN PULAU JAWA • 2020–2026</div>
        <h1>Peta & Tren Struktur Gender Pulau Jawa</h1>
        <p>Eksplorasi sebaran wilayah yang didominasi penduduk perempuan, proyeksi titik keseimbangan gender di masa depan, serta pengelompokan 119 kabupaten/kota.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
c1.markdown(
    stat_card(
        f"POPULASI {pilih_tahun_peta}",
        f"{angka(kab_peta['Total'].sum() / 1e6, 2)} Juta Jiwa",
        f"Tersebar di {tot_daerah} kabupaten/kota ({len(pilih_prov)} provinsi)",
        bg="#EFF6FF",
        fg=BLUE,
    ),
    unsafe_allow_html=True,
)
c2.markdown(
    stat_card(
        f"DOMINAN PEREMPUAN ({pilih_tahun_peta})",
        f"{jml_p_lebih} dari {tot_daerah} Daerah",
        f"Sekitar {angka(jml_p_lebih / max(1, tot_daerah) * 100, 0)}% wilayah punya lebih banyak perempuan",
        bg="#FFF1F2",
        fg=PINK,
    ),
    unsafe_allow_html=True,
)
c3.markdown(
    stat_card(
        "PERKIRAAN TITIK SEIMBANG",
        teks_temu,
        sub_temu,
        bg="#ECFDF5",
        fg=EMERALD,
    ),
    unsafe_allow_html=True,
)

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------------
# 3 TAB UTAMA
# ----------------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "🗺️ Peta Sebaran Wilayah",
    "📈 Proyeksi Masa Depan",
    "🧩 Kelompok & Simulasi",
])

# ==================================================================================
# TAB 1: PETA SEBARAN WILAYAH
# ==================================================================================
with tab1:
    st.markdown(f'<div class="title-section">Sebaran Penduduk Pulau Jawa ({pilih_tahun_peta})</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle-section">Titik <b>merah muda</b> menandakan jumlah perempuan lebih banyak dari laki-laki, '
        'sedangkan titik <b>biru</b> menandakan laki-laki lebih banyak. Arahkan kursor ke titik untuk detail.</div>',
        unsafe_allow_html=True,
    )

    f1, f2 = st.columns([1.4, 1])
    with f1:
        filter_peta = st.radio(
            "Tampilkan Titik:",
            ["Semua Wilayah", "Dominan Perempuan Saja", "Dominan Laki-laki Saja"],
            horizontal=True,
        )
    with f2:
        cari_daerah = st.text_input(
            "Cari Kota / Kabupaten di Peta:",
            value="" if daerah_sorot == "— Pilih Kabupaten/Kota —" else daerah_sorot,
            placeholder="Ketik nama daerah, misal: Yogyakarta, Surabaya...",
        )

    peta_df = kab_peta.merge(fit_fil[["Tipologi"]], on="Daerah", how="left").dropna(subset=["Lat", "Lon"]).copy()
    peta_df["Status_Bersih"] = np.where(
        peta_df["Rasio"] < 100,
        "Perempuan Lebih Banyak",
        "Laki-laki Lebih Banyak",
    )

    if filter_peta == "Dominan Perempuan Saja":
        peta_df = peta_df[peta_df["Rasio"] < 100].copy()
    elif filter_peta == "Dominan Laki-laki Saja":
        peta_df = peta_df[peta_df["Rasio"] >= 100].copy()

    peta_df["Teks_Hover"] = (
        "<b>" + peta_df["Daerah"] + "</b> (" + peta_df["Provinsi_Rapi"] + ")<br>"
        + "Total: " + peta_df["Total"].map(lambda x: angka(x, 0)) + " jiwa<br>"
        + "Perempuan: " + peta_df["P"].map(lambda x: angka(x, 0)) + " | Laki-laki: " + peta_df["L"].map(lambda x: angka(x, 0)) + "<br>"
        + "Rasio: <b>" + peta_df["Rasio"].map(lambda x: angka(x, 1)) + "</b> L per 100 P"
    )

    pop_min = float(kab_peta["Total"].min())
    pop_max = float(kab_peta["Total"].max())
    denom = max(1.0, np.sqrt(pop_max) - np.sqrt(pop_min))
    peta_df["Ukuran"] = 11.0 + 14.0 * (np.sqrt(peta_df["Total"]) - np.sqrt(pop_min)) / denom

    use_new_map = hasattr(go, "Scattermap")
    fig_map = go.Figure()

    for label_kat, warna_kat in [("Perempuan Lebih Banyak", PINK), ("Laki-laki Lebih Banyak", BLUE)]:
        sub_kat = peta_df[peta_df["Status_Bersih"] == label_kat]
        if sub_kat.empty:
            continue
        t_args = dict(
            lat=sub_kat["Lat"],
            lon=sub_kat["Lon"],
            mode="markers",
            name=f"{label_kat} ({len(sub_kat)} daerah)",
            marker=dict(size=sub_kat["Ukuran"], color=warna_kat, opacity=0.9),
            customdata=sub_kat[["Teks_Hover"]].to_numpy(),
            hovertemplate="%{customdata[0]}<extra></extra>",
        )
        fig_map.add_trace(go.Scattermap(**t_args) if use_new_map else go.Scattermapbox(**t_args))

    center_lat, center_lon, zoom_val = -7.25, 110.25, 6.4
    if cari_daerah.strip():
        cocok = peta_df[peta_df["Daerah"].str.contains(cari_daerah.strip(), case=False, na=False)]
        if not cocok.empty:
            h_args = dict(
                lat=cocok["Lat"],
                lon=cocok["Lon"],
                mode="markers+text",
                marker=dict(size=28, color=AMBER, opacity=0.95),
                text=cocok["Daerah"],
                textposition="top center",
                textfont=dict(size=13, color=INK),
                name="Daerah Dipilih",
                hoverinfo="skip",
            )
            fig_map.add_trace(go.Scattermap(**h_args) if use_new_map else go.Scattermapbox(**h_args))
            if len(cocok) == 1:
                center_lat = float(cocok["Lat"].iloc[0])
                center_lon = float(cocok["Lon"].iloc[0])
                zoom_val = 8.6

    map_cfg = dict(style="carto-positron", center=dict(lat=center_lat, lon=center_lon), zoom=zoom_val)
    if use_new_map:
        fig_map.update_layout(map=map_cfg)
    else:
        fig_map.update_layout(mapbox=map_cfg)
    fig_map.update_layout(
        height=480,
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=13)),
    )
    st.plotly_chart(fig_map, width="stretch")

    st.markdown(
        f'<div class="highlight-box" style="--accent:{PINK}">'
        f'<strong>Intisari Peta:</strong> Wilayah dengan penduduk perempuan lebih banyak mengelompok kuat di '
        f'<strong>DI Yogyakarta</strong>, <strong>Jawa Timur</strong>, dan sebagian <strong>Jawa Tengah</strong>. '
        f'Sebaliknya, <strong>Banten</strong> dan <strong>Jawa Barat</strong> masih didominasi penduduk laki-laki.'
        f'</div>',
        unsafe_allow_html=True,
    )

    with st.expander("📋 Lihat Tabel Rincian Angka per Kabupaten/Kota"):
        df_tabel = peta_df[["Daerah", "Provinsi_Rapi", "Total", "P", "L", "Rasio", "Status_Bersih"]].copy()
        df_tabel = df_tabel.rename(columns={
            "Provinsi_Rapi": "Provinsi",
            "Total": "Total Penduduk",
            "P": "Perempuan",
            "L": "Laki-laki",
            "Rasio": "Rasio (L/100 P)",
            "Status_Bersih": "Keterangan",
        }).sort_values("Rasio (L/100 P)")
        st.dataframe(
            df_tabel.style.format({
                "Total Penduduk": "{:,.0f}",
                "Perempuan": "{:,.0f}",
                "Laki-laki": "{:,.0f}",
                "Rasio (L/100 P)": "{:.2f}",
            }),
            hide_index=True,
            width="stretch",
        )

# ==================================================================================
# TAB 2: PROYEKSI MASA DEPAN
# ==================================================================================
with tab2:
    st.markdown('<div class="title-section">Kapan Jumlah Perempuan Melampaui Laki-laki?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle-section">Geser tahun target di bawah untuk melihat perkiraan rasio dan jumlah penduduk Pulau Jawa di masa depan.</div>',
        unsafe_allow_html=True,
    )

    tahun_cek = st.slider(
        "Pilih Tahun Target:",
        min_value=thn_akhir + 1,
        max_value=2055,
        value=2036,
        step=1,
    )

    thn_proj = np.arange(thn_akhir, 2056)
    dt = thn_proj - thn_akhir
    L_proj = d_akhir["L"] * ((1 + laju_l / 100) ** dt)
    P_proj = d_akhir["P"] * ((1 + laju_p / 100) ** dt)
    R_proj = L_proj / P_proj * 100

    idx_cek = int(tahun_cek - thn_akhir)
    L_cek, P_cek, R_cek = L_proj[idx_cek], P_proj[idx_cek], R_proj[idx_cek]
    selisih_cek = P_cek - L_cek

    m1, m2, m3 = st.columns(3)
    m1.markdown(
        stat_card(
            f"RASIO TAHUN {tahun_cek}",
            f"{angka(R_cek, 2)}",
            "Perempuan lebih banyak" if R_cek < 100 else "Laki-laki lebih banyak",
            bg="#FFF1F2" if R_cek < 100 else "#EFF6FF",
            fg=PINK if R_cek < 100 else BLUE,
        ),
        unsafe_allow_html=True,
    )
    m2.markdown(
        stat_card(
            f"PENDUDUK PEREMPUAN ({tahun_cek})",
            f"{angka(P_cek / 1e6, 2)} Juta",
            f"Tumbuh {angka(laju_p, 2)}% per tahun",
            bg="#FFF1F2",
            fg=PINK,
        ),
        unsafe_allow_html=True,
    )
    m3.markdown(
        stat_card(
            f"PENDUDUK LAKI-LAKI ({tahun_cek})",
            f"{angka(L_cek / 1e6, 2)} Juta",
            f"Selisih: {angka(abs(selisih_cek) / 1e6, 2)} juta {'lebih banyak perempuan' if selisih_cek >= 0 else 'lebih banyak laki-laki'}",
            bg="#EFF6FF",
            fg=BLUE,
        ),
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    fig_r = go.Figure()
    fig_r.add_hrect(y0=97.5, y1=100, fillcolor="#FFE4E6", opacity=0.45, line_width=0)
    fig_r.add_trace(go.Scatter(
        x=ag_tahun.index, y=ag_tahun["Rasio"],
        mode="lines+markers", name="Data Aktual (2020–2026)",
        line=dict(color=INK, width=3.5), marker=dict(size=8),
    ))
    fig_r.add_trace(go.Scatter(
        x=thn_proj, y=R_proj,
        mode="lines", name="Garis Proyeksi",
        line=dict(color=EMERALD, width=3, dash="dash"),
    ))
    fig_r.add_hline(y=100, line_color=PINK, line_width=2, annotation_text="Batas Seimbang (100)")
    if tahun_temu and thn_awal <= tahun_temu <= 2055:
        fig_r.add_trace(go.Scatter(
            x=[tahun_temu], y=[100], mode="markers+text",
            marker=dict(color=PINK, size=12),
            text=[f"Titik Seimbang (~{int(round(tahun_temu))})"],
            textposition="top right",
            name="Titik Seimbang",
        ))
    fig_r.add_trace(go.Scatter(
        x=[tahun_cek], y=[R_cek], mode="markers+text",
        marker=dict(color=AMBER, size=15, line=dict(color=INK, width=2)),
        text=[f"  {tahun_cek}: {angka(R_cek, 2)}"],
        textposition="bottom right",
        name=f"Tahun Target ({tahun_cek})",
    ))
    fig_r.update_layout(
        height=400,
        yaxis_title="Rasio (Laki-laki per 100 Perempuan)",
        xaxis_title="Tahun",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(l=20, r=20, t=20, b=20),
        legend=dict(orientation="h", y=1.08, x=0),
    )
    st.plotly_chart(fig_r, width="stretch")

    with st.expander("📊 Lihat Perbandingan Tren Antar Provinsi di Pulau Jawa"):
        prov_tren = kab_fil.groupby(["Tahun", "Provinsi"])[["L", "P"]].sum().reset_index()
        prov_tren["Rasio"] = prov_tren["L"] / prov_tren["P"] * 100
        prov_tren["Provinsi_Rapi"] = prov_tren["Provinsi"].map(nama_prov_rapi)

        fig_p = px.line(
            prov_tren, x="Tahun", y="Rasio", color="Provinsi_Rapi",
            markers=True,
            color_discrete_map={nama_prov_rapi(k): v for k, v in WARNA_PROV.items()},
        )
        fig_p.add_hline(y=100, line_color=PINK, line_dash="dash", annotation_text="Batas 100")
        fig_p.update_layout(
            yaxis_title="Rasio (L per 100 P)",
            xaxis_title="Tahun",
            legend_title="",
            height=360,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig_p, width="stretch")

# ==================================================================================
# TAB 3: KELOMPOK WILAYAH & SIMULATOR SEDERHANA
# ==================================================================================
with tab3:
    st.markdown('<div class="title-section">Pengelompokan Wilayah & Simulasi Prediksi</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle-section">Pola 119 kabupaten/kota di Pulau Jawa terbagi menjadi 3 tipe utama, dan kondisi awalnya dapat memprediksi status gender di masa depan.</div>',
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.25, 1], gap="large")

    with col_left:
        st.markdown("#### 3 Tipe Karakteristik Wilayah")
        if len(fit_fil) >= 6:
            fig_km = px.scatter(
                fit_fil.reset_index(),
                x="Penduduk_Akhir",
                y="rasio_akhir",
                color="Tipologi",
                hover_name="Daerah",
                hover_data={"Provinsi_Rapi": True, "rasio_akhir": ":.2f", "Penduduk_Akhir": ":,.0f"},
                log_x=True,
                color_discrete_map={
                    "Tipe 1: Dominan Perempuan (Tumbuh Lambat)": PINK,
                    "Tipe 2: Kota Seimbang (Tumbuh Cepat)": EMERALD,
                    "Tipe 3: Kabupaten Besar Dominan Laki-laki": BLUE,
                },
                category_orders={"Tipologi": [
                    "Tipe 1: Dominan Perempuan (Tumbuh Lambat)",
                    "Tipe 2: Kota Seimbang (Tumbuh Cepat)",
                    "Tipe 3: Kabupaten Besar Dominan Laki-laki",
                ]},
                height=380,
            )
            fig_km.add_hline(y=100, line_color=INK, line_dash="dash", annotation_text="Batas 100")
            fig_km.update_layout(
                xaxis_title="Jumlah Penduduk 2026",
                yaxis_title="Rasio Gender 2026",
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                legend=dict(orientation="h", y=-0.25, x=0, title=""),
                margin=dict(l=15, r=15, t=10, b=15),
            )
            st.plotly_chart(fig_km, width="stretch")
        else:
            st.info("Pilih minimal 2 provinsi di menu samping untuk melihat pengelompokan.")

    with col_right:
        st.markdown("#### Simulasi Prediksi Wilayah")
        if gnb is not None:
            st.caption(f"Akurasi model prediksi berdasarkan pola data 2020–2026: **{angka(acc_gnb * 100, 0)}%**")
            in_rasio = st.slider("Rasio Awal Tahun 2020", 94.0, 106.0, 99.5, 0.1)
            in_pop = st.number_input("Jumlah Penduduk 2020", 50000, 5500000, 900000, 50000)
            in_laju = st.slider("Pertumbuhan per Tahun (%)", -0.5, 2.5, 0.8, 0.05)
            in_kota = st.radio("Status Wilayah", ["Kota", "Kabupaten"], horizontal=True)

            df_uji = pd.DataFrame([{
                "rasio_awal": float(in_rasio),
                "log_total_awal": float(np.log10(in_pop)),
                "laju_%": float(in_laju),
                "is_kota": 1 if in_kota == "Kota" else 0,
            }])
            pred = gnb.predict(df_uji)[0]
            prob = gnb.predict_proba(df_uji)[0][pred] * 100
            hasil = le_status.inverse_transform([pred])[0]

            is_p = "Perempuan" in hasil
            st.markdown(
                stat_card(
                    "HASIL PREDIKSI 2026",
                    hasil,
                    f"Tingkat keyakinan model: {angka(prob, 0)}%",
                    bg="#FFF1F2" if is_p else "#EFF6FF",
                    fg=PINK if is_p else BLUE,
                ),
                unsafe_allow_html=True,
            )
        else:
            st.info("Pilih lebih dari 1 provinsi di menu samping untuk mengaktifkan simulasi.")
