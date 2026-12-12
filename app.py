import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Public Service Review Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "reviews.csv"

POSITIVE_WORDS = {
    "bagus", "baik", "puas", "mudah", "membantu", "cepat", "jelas",
    "lancar", "ramah", "praktis", "stabil", "lengkap", "memuaskan",
    "berguna", "terima kasih", "sederhana", "berfungsi"
}
NEGATIVE_WORDS = {
    "error", "lambat", "lemot", "gagal", "sulit", "kecewa", "buruk",
    "tidak", "belum", "susah", "bermasalah", "tertutup", "rusak",
    "terpotong", "mengecewakan", "terhambat", "tidak bisa"
}
TOPIC_KEYWORDS = {
    "Akses & Login": ["login", "masuk", "akun", "password", "otp", "daftar"],
    "Performa Aplikasi": ["lambat", "lemot", "loading", "hang", "error", "crash", "tertutup"],
    "Pelayanan": ["petugas", "layanan", "respon", "dilayani", "antrean", "antrian", "balasan"],
    "Pembayaran": ["bayar", "pembayaran", "tagihan", "transaksi", "saldo"],
    "Fitur & Informasi": ["fitur", "informasi", "data", "menu", "pencarian", "status"],
    "Pendaftaran & Pengajuan": ["pendaftaran", "pengajuan", "permohonan", "administrasi"],
}

def clean_text(value):
    value = str(value).lower()
    value = re.sub(r"https?://\S+|www\.\S+", " ", value)
    value = re.sub(r"[^a-zA-ZÀ-ÿ\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()

def detect_topic(review):
    text = clean_text(review)
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(word in text for word in keywords):
            return topic
    return "Lainnya"

def explain_review(review, label):
    text = clean_text(review)
    pos = sorted([w for w in POSITIVE_WORDS if w in text], key=len, reverse=True)
    neg = sorted([w for w in NEGATIVE_WORDS if w in text], key=len, reverse=True)
    if label == "positif":
        evidence = pos[:5]
        reason = "Ulasan mengandung ungkapan pengalaman baik, kepuasan, kemudahan, atau manfaat."
    elif label == "negatif":
        evidence = neg[:5]
        reason = "Ulasan mengandung keluhan, hambatan, kegagalan, atau ketidakpuasan."
    elif label == "netral":
        evidence = []
        reason = "Ulasan tidak menunjukkan penilaian positif atau negatif yang cukup jelas."
    else:
        evidence = pos[:3] + neg[:3]
        reason = "Sentimen belum diberi label. Periksa isi ulasan dan tentukan label secara manual."
    if evidence:
        reason += " Indikator teks yang ditemukan: " + ", ".join(evidence) + "."
    else:
        reason += " Tidak ditemukan kata indikator utama dari daftar sederhana."
    return reason, evidence

@st.cache_data
def load_default_data():
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame(columns=["tanggal", "aplikasi", "ulasan", "sentimen"])

def prepare_data(data):
    data = data.copy()
    if "ulasan" not in data.columns:
        raise ValueError("File harus memiliki kolom 'ulasan'.")
    data["ulasan"] = data["ulasan"].fillna("").astype(str)
    data = data[data["ulasan"].str.strip() != ""].copy()
    for col, default in [("tanggal", ""), ("aplikasi", "Tidak disebutkan"),
                         ("sentimen", "Belum diberi label"), ("sumber_data", "Unggahan pengguna")]:
        if col not in data.columns:
            data[col] = default
    data["sentimen"] = data["sentimen"].fillna("Belum diberi label").astype(str).str.lower().str.strip()
    data["topik"] = data["ulasan"].apply(detect_topic)
    data["tanggal"] = pd.to_datetime(data["tanggal"], errors="coerce")
    return data.reset_index(drop=True)

st.markdown("""
<style>
.main {background: #f6f8fc;}
.block-container {padding-top: 1.8rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: white; padding: 16px; border: 1px solid #e8edf5; border-radius: 14px;}
div[data-testid="stSidebar"] {background: #101b35;}
div[data-testid="stSidebar"] * {color: #f4f7ff;}
.review-card {padding: 14px 16px; border: 1px solid #e6ebf3; border-radius: 12px; background: white; margin-bottom: 8px;}
.small-muted {color: #64748b; font-size: 0.88rem;}
</style>
""", unsafe_allow_html=True)

st.title("📊 Public Service Review Analyzer")
st.caption("Dashboard analisis sentimen, topik keluhan, dan pembacaan ulasan aplikasi layanan publik.")

with st.sidebar:
    st.markdown("## 🧭 Navigasi")
    page = st.radio("Pilih halaman", ["Dashboard", "Baca & Analisis Ulasan", "Data & Ekspor", "Tentang Proyek"])
    st.markdown("---")
    st.markdown("**Sumber data**")
    st.caption("Dataset bawaan berisi 2.000 ulasan simulasi untuk uji fitur. Bukan ulasan asli masyarakat.")

default_df = prepare_data(load_default_data())
data = default_df
uploaded = None
if page in ["Dashboard", "Baca & Analisis Ulasan", "Data & Ekspor"]:
    with st.sidebar:
        uploaded = st.file_uploader("Ganti dataset dengan CSV", type=["csv"], help="CSV wajib memiliki kolom ulasan. Kolom sentimen bersifat opsional.")
    if uploaded is not None:
        try:
            data = prepare_data(pd.read_csv(uploaded))
            st.sidebar.success(f"{len(data):,} baris berhasil dimuat.")
        except Exception as exc:
            st.sidebar.error(f"CSV tidak dapat dibaca: {exc}")
            data = default_df

if page == "Dashboard":
    st.subheader("Ringkasan keseluruhan")
    total = len(data)
    pos = int((data["sentimen"] == "positif").sum())
    neg = int((data["sentimen"] == "negatif").sum())
    other = total - pos - neg
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total ulasan", f"{total:,}")
    c2.metric("Positif", f"{pos:,}")
    c3.metric("Negatif", f"{neg:,}")
    c4.metric("Belum berlabel / lainnya", f"{other:,}")
    if total:
        st.markdown("### Gambaran sentimen dan topik")
        left, right = st.columns(2)
        with left:
            counts = data["sentimen"].value_counts().rename_axis("Sentimen").reset_index(name="Jumlah")
            st.plotly_chart(px.pie(counts, names="Sentimen", values="Jumlah", hole=.48,
                                   title="Proporsi sentimen"), use_container_width=True)
        with right:
            topics = data["topik"].value_counts().rename_axis("Topik").reset_index(name="Jumlah")
            st.plotly_chart(px.bar(topics, x="Topik", y="Jumlah", title="Topik yang sering dibahas",
                                   color="Jumlah"), use_container_width=True)
        if data["tanggal"].notna().any():
            trend_data = data.dropna(subset=["tanggal"]).copy()
            trend_data["Minggu"] = trend_data["tanggal"].dt.to_period("W").dt.start_time
            trend = trend_data.groupby(["Minggu", "sentimen"]).size().reset_index(name="Jumlah")
            st.plotly_chart(px.line(trend, x="Minggu", y="Jumlah", color="sentimen",
                                    markers=True, title="Tren ulasan berdasarkan tanggal"),
                            use_container_width=True)
        st.markdown("### Contoh ulasan terbaru")
        st.dataframe(data[["tanggal", "aplikasi", "ulasan", "sentimen", "topik"]].head(12),
                     use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada data ulasan. Unggah CSV melalui panel samping.")

elif page == "Baca & Analisis Ulasan":
    st.subheader("📖 Membaca analisis setiap ulasan")
    st.write("Cari ulasan, saring berdasarkan sentimen/topik, lalu buka **Lihat analisis** untuk membaca alasan dan indikator teks.")
    f1, f2, f3 = st.columns([2, 1, 1])
    with f1:
        search = st.text_input("Cari kata atau kalimat", placeholder="Contoh: login, pembayaran, petugas...")
    with f2:
        sentiment_options = ["Semua"] + sorted(data["sentimen"].dropna().unique().tolist())
        sentiment_filter = st.selectbox("Sentimen", sentiment_options)
    with f3:
        topic_options = ["Semua"] + sorted(data["topik"].dropna().unique().tolist())
        topic_filter = st.selectbox("Topik", topic_options)
    filtered = data.copy()
    if search:
        filtered = filtered[filtered["ulasan"].str.contains(search, case=False, na=False)]
    if sentiment_filter != "Semua":
        filtered = filtered[filtered["sentimen"] == sentiment_filter]
    if topic_filter != "Semua":
        filtered = filtered[filtered["topik"] == topic_filter]
    st.caption(f"Menampilkan {len(filtered):,} dari {len(data):,} ulasan.")
    page_size = st.selectbox("Jumlah ulasan per halaman", [10, 20, 50, 100], index=1)
    pages = max(1, (len(filtered) + page_size - 1) // page_size)
    page_no = st.number_input("Halaman", min_value=1, max_value=pages, value=1, step=1)
    start = (int(page_no) - 1) * page_size
    current = filtered.iloc[start:start + page_size]
    if current.empty:
        st.warning("Tidak ada ulasan yang cocok dengan pencarian atau filter.")
    for idx, row in current.iterrows():
        label = str(row["sentimen"]).capitalize()
        with st.expander(f"{label} · {row['topik']} · Ulasan #{idx + 1}"):
            st.markdown(f"**Isi ulasan:** {row['ulasan']}")
            reason, evidence = explain_review(row["ulasan"], row["sentimen"])
            a, b = st.columns(2)
            with a:
                st.markdown("**Hasil pembacaan**")
                st.write(reason)
            with b:
                st.markdown("**Informasi ulasan**")
                st.write(f"**Aplikasi:** {row['aplikasi']}")
                st.write(f"**Tanggal:** {row['tanggal'].date() if pd.notna(row['tanggal']) else 'Tidak tersedia'}")
                st.write(f"**Topik:** {row['topik']}")
                st.write(f"**Label:** {row['sentimen']}")
            st.caption("Catatan: alasan dibuat dengan pencocokan kata kunci sederhana, bukan pemahaman bahasa tingkat manusia. Periksa kembali untuk keputusan penelitian.")
    if len(filtered):
        st.download_button("⬇️ Unduh hasil filter", filtered.to_csv(index=False).encode("utf-8-sig"),
                           "hasil_filter_ulasan.csv", "text/csv")

elif page == "Data & Ekspor":
    st.subheader("📁 Data ulasan")
    st.write("Periksa isi dataset, distribusi label, dan unduh data yang sedang digunakan.")
    st.metric("Jumlah baris aktif", f"{len(data):,}")
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Unduh seluruh data CSV", data.to_csv(index=False).encode("utf-8-sig"),
                       "dataset_ulasan_aktif.csv", "text/csv")
    st.info("Untuk penelitian, ganti dataset simulasi dengan ulasan asli yang dikumpulkan secara sah. Jangan melaporkan data simulasi sebagai hasil survei.")

else:
    st.subheader("Tentang Proyek")
    st.markdown("""
    **Public Service Review Analyzer** membantu membaca dan merangkum ulasan masyarakat pada aplikasi layanan publik.

    **Fitur aplikasi**
    - Dashboard jumlah ulasan positif, negatif, dan label lainnya.
    - Grafik distribusi sentimen, topik, dan tren tanggal.
    - Pencarian serta filter berdasarkan sentimen dan topik.
    - Pembacaan analisis per ulasan beserta indikator kata yang ditemukan.
    - Unggah dataset CSV dan unduh hasil analisis.

    **Catatan dataset bawaan**
    Dataset awal berisi **2.000 ulasan simulasi**: 1.000 positif dan 1.000 negatif. Ulasan dibuat untuk menguji fungsi aplikasi, bukan dikumpulkan dari pengguna sungguhan.

    **Batasan analisis**
    Pembacaan alasan saat ini menggunakan aturan kata kunci sederhana. Sarkasme, konteks kalimat, dan negasi kompleks dapat menyebabkan salah klasifikasi. Untuk penelitian akademik, lakukan anotasi manual dan evaluasi model menggunakan data nyata.
    """)
    st.markdown("### Target pengembangan penelitian")
    st.markdown("""
    1. Kumpulkan minimal 2.000 ulasan asli dari sumber yang diizinkan.
    2. Beri label manual pada sampel yang memadai dengan panduan anotasi.
    3. Bandingkan TF-IDF + Logistic Regression dengan model transformer seperti IndoBERT.
    4. Laporkan Macro-F1 dan confusion matrix pada data uji.
    """)
