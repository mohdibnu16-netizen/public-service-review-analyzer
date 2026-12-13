import re
import pickle
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import numpy as np

# Import preprocessing function
from src.preprocess import preprocess_text

st.set_page_config(
    page_title="Public Service Review Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "reviews.csv"
MODEL_DIR = Path(__file__).parent / "models"

# Topic detection keywords
TOPIC_KEYWORDS = {
    "Akses & Login": ["login", "masuk", "akun", "password", "otp", "daftar"],
    "Performa Aplikasi": ["lambat", "lemot", "loading", "hang", "error", "crash", "tertutup"],
    "Pelayanan": ["petugas", "layanan", "respon", "dilayani", "antrean", "antrian", "balasan"],
    "Pembayaran": ["bayar", "pembayaran", "tagihan", "transaksi", "saldo"],
    "Fitur & Informasi": ["fitur", "informasi", "data", "menu", "pencarian", "status"],
    "Pendaftaran & Pengajuan": ["pendaftaran", "pengajuan", "permohonan", "administrasi"],
}


@st.cache_resource
def load_ml_model():
    """
    Load trained ML model dan vectorizer
    """
    try:
        # Find latest model files
        model_files = list(MODEL_DIR.glob("logistic_regression_*.pkl"))
        vectorizer_files = list(MODEL_DIR.glob("vectorizer_*.pkl"))
        
        if not model_files or not vectorizer_files:
            return None, None, "keyword"
        
        # Get latest files
        latest_model = max(model_files, key=lambda x: x.stat().st_mtime)
        latest_vectorizer = max(vectorizer_files, key=lambda x: x.stat().st_mtime)
        
        with open(latest_model, 'rb') as f:
            model = pickle.load(f)
        
        with open(latest_vectorizer, 'rb') as f:
            vectorizer = pickle.load(f)
        
        return model, vectorizer, "ml"
    except Exception as e:
        st.sidebar.warning(f"ML model tidak dapat dimuat: {e}. Menggunakan keyword-based.")
        return None, None, "keyword"


def predict_sentiment_ml(text, model, vectorizer):
    """
    Predict sentiment menggunakan ML model
    """
    if model is None or vectorizer is None:
        return "belum diberi label"
    
    try:
        # Preprocess text
        cleaned_text = preprocess_text(
            text,
            lowercase=True,
            remove_url=True,
            remove_mention=True,
            remove_emoji=True,
            remove_number=True,
            normalize_slang_words=True,
            remove_punct=True,
            remove_stopwords=False,
            apply_stemming=True
        )
        
        # Transform dengan vectorizer
        text_tfidf = vectorizer.transform([cleaned_text])
        
        # Predict
        prediction = model.predict(text_tfidf)[0]
        
        # Get probability if available
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(text_tfidf)[0]
            confidence = max(proba)
            return prediction, confidence
        
        return prediction, None
    except Exception as e:
        st.error(f"Error saat prediksi: {e}")
        return "error", None


def predict_sentiment_keyword(text):
    """
    Keyword-based sentiment (fallback method)
    """
    POSITIVE_WORDS = {
        "bagus", "baik", "puas", "mudah", "membantu", "cepat", "jelas",
        "lancar", "ramah", "praktis", "stabil", "lengkap", "memuaskan",
        "berguna", "terima kasih", "sederhana", "berfungsi", "mantap", "keren"
    }
    NEGATIVE_WORDS = {
        "error", "lambat", "lemot", "gagal", "sulit", "kecewa", "buruk",
        "tidak", "belum", "susah", "bermasalah", "tertutup", "rusak",
        "terpotong", "mengecewakan", "terhambat", "tidak bisa", "crash", "hang"
    }
    
    text_lower = text.lower()
    pos_count = sum(1 for word in POSITIVE_WORDS if word in text_lower)
    neg_count = sum(1 for word in NEGATIVE_WORDS if word in text_lower)
    
    if pos_count > neg_count:
        return "positif"
    elif neg_count > pos_count:
        return "negatif"
    else:
        return "netral"


def detect_topic(review):
    text = review.lower()
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(word in text for word in keywords):
            return topic
    return "Lainnya"


def explain_review(review, label, method="keyword"):
    """
    Explain prediction
    """
    if method == "ml":
        return f"Prediksi sentimen menggunakan model Machine Learning (TF-IDF + Logistic Regression) yang telah dilatih pada dataset ulasan layanan publik.", []
    else:
        POSITIVE_WORDS = {"bagus", "baik", "puas", "mudah", "membantu", "cepat", "mantap"}
        NEGATIVE_WORDS = {"error", "lambat", "gagal", "buruk", "kecewa", "crash"}
        
        text_lower = review.lower()
        pos = [w for w in POSITIVE_WORDS if w in text_lower]
        neg = [w for w in NEGATIVE_WORDS if w in text_lower]
        
        if label == "positif":
            return f"Ulasan mengandung kata positif: {', '.join(pos) if pos else 'tidak ditemukan'}", pos
        elif label == "negatif":
            return f"Ulasan mengandung kata negatif: {', '.join(neg) if neg else 'tidak ditemukan'}", neg
        else:
            return "Sentimen netral atau tidak jelas.", []


@st.cache_data
def load_default_data():
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame(columns=["tanggal", "aplikasi", "ulasan", "sentimen"])


def prepare_data(data, model=None, vectorizer=None, method="keyword"):
    data = data.copy()
    if "ulasan" not in data.columns:
        raise ValueError("File harus memiliki kolom 'ulasan'.")
    
    data["ulasan"] = data["ulasan"].fillna("").astype(str)
    data = data[data["ulasan"].str.strip() != ""].copy()
    
    for col, default in [("tanggal", ""), ("aplikasi", "Tidak disebutkan")]:
        if col not in data.columns:
            data[col] = default
    
    # Predict sentiment if not available
    if "sentimen" not in data.columns or data["sentimen"].isna().any():
        st.info(f"Memprediksi sentimen menggunakan {method.upper()} model...")
        predictions = []
        
        for text in data["ulasan"]:
            if method == "ml" and model is not None:
                pred, _ = predict_sentiment_ml(text, model, vectorizer)
                predictions.append(pred)
            else:
                predictions.append(predict_sentiment_keyword(text))
        
        data["sentimen"] = predictions
    
    data["sentimen"] = data["sentimen"].fillna("netral").astype(str).str.lower().str.strip()
    data["topik"] = data["ulasan"].apply(detect_topic)
    data["tanggal"] = pd.to_datetime(data["tanggal"], errors="coerce")
    
    return data.reset_index(drop=True)


# Custom CSS
st.markdown("""
<style>
.main {background: #f6f8fc;}
.block-container {padding-top: 1.8rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: white; padding: 16px; border: 1px solid #e8edf5; border-radius: 14px;}
div[data-testid="stSidebar"] {background: #101b35;}
div[data-testid="stSidebar"] * {color: #f4f7ff;}
.review-card {padding: 14px 16px; border: 1px solid #e6ebf3; border-radius: 12px; background: white; margin-bottom: 8px;}
.small-muted {color: #64748b; font-size: 0.88rem;}
.prediction-box {
    padding: 16px;
    border-radius: 8px;
    border: 2px solid #e8edf5;
    background: white;
    margin: 10px 0;
}
</style>
""", unsafe_allow_html=True)

st.title("📊 Public Service Review Analyzer")
st.caption("Dashboard analisis sentimen menggunakan Machine Learning untuk ulasan aplikasi layanan publik Indonesia.")

# Load ML model
model, vectorizer, method = load_ml_model()

with st.sidebar:
    st.markdown("## 🧭 Navigasi")
    page = st.radio("Pilih halaman", [
        "Dashboard", 
        "Prediksi Sentimen (ML)", 
        "Baca & Analisis Ulasan", 
        "Data & Ekspor", 
        "Tentang Proyek"
    ])
    st.markdown("---")
    
    # Model info
    st.markdown("**🤖 Model Info**")
    if method == "ml":
        st.success("✓ ML Model Active")
        st.caption("TF-IDF + Logistic Regression")
    else:
        st.warning("⚠ Keyword-based")
        st.caption("ML model belum tersedia")
    
    st.markdown("---")
    st.markdown("**📊 Sumber Data**")
    st.caption("Dataset berisi 2.500 ulasan aplikasi layanan publik Indonesia.")

# Load data
default_df = prepare_data(load_default_data(), model, vectorizer, method)
data = default_df
uploaded = None

if page in ["Dashboard", "Baca & Analisis Ulasan", "Data & Ekspor"]:
    with st.sidebar:
        uploaded = st.file_uploader("Upload CSV Baru", type=["csv"], 
                                   help="CSV harus memiliki kolom 'ulasan'")
    if uploaded is not None:
        try:
            uploaded_df = pd.read_csv(uploaded)
            data = prepare_data(uploaded_df, model, vectorizer, method)
            st.sidebar.success(f"✓ {len(data):,} baris dimuat")
        except Exception as exc:
            st.sidebar.error(f"Error: {exc}")
            data = default_df

# ============ DASHBOARD PAGE ============
if page == "Dashboard":
    st.subheader("📈 Ringkasan Keseluruhan")
    
    total = len(data)
    pos = int((data["sentimen"] == "positif").sum())
    neg = int((data["sentimen"] == "negatif").sum())
    neu = int((data["sentimen"] == "netral").sum())
    other = total - pos - neg - neu
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Ulasan", f"{total:,}")
    c2.metric("😊 Positif", f"{pos:,}", delta=f"{pos/total*100:.1f}%")
    c3.metric("😞 Negatif", f"{neg:,}", delta=f"{neg/total*100:.1f}%")
    c4.metric("😐 Netral", f"{neu:,}", delta=f"{neu/total*100:.1f}%")
    
    if total:
        st.markdown("### 📊 Visualisasi Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart sentiment
            sent_counts = data["sentimen"].value_counts().reset_index()
            sent_counts.columns = ["Sentimen", "Jumlah"]
            fig_pie = px.pie(sent_counts, names="Sentimen", values="Jumlah",
                            title="Distribusi Sentimen", hole=0.4)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Bar chart topics
            topic_counts = data["topik"].value_counts().head(8).reset_index()
            topic_counts.columns = ["Topik", "Jumlah"]
            fig_bar = px.bar(topic_counts, x="Topik", y="Jumlah",
                            title="Topik Paling Banyak Dibahas",
                            color="Jumlah", color_continuous_scale="blues")
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Trend over time
        if data["tanggal"].notna().sum() > 10:
            st.markdown("### 📅 Tren Sentimen Berdasarkan Waktu")
            trend_data = data.dropna(subset=["tanggal"]).copy()
            trend_data["Bulan"] = trend_data["tanggal"].dt.to_period("M").dt.to_timestamp()
            trend_counts = trend_data.groupby(["Bulan", "sentimen"]).size().reset_index(name="Jumlah")
            
            fig_trend = px.line(trend_counts, x="Bulan", y="Jumlah", color="sentimen",
                               markers=True, title="Tren Ulasan Per Bulan")
            st.plotly_chart(fig_trend, use_container_width=True)
        
        # Sample data
        st.markdown("### 📝 Contoh Ulasan Terbaru")
        st.dataframe(
            data[["tanggal", "aplikasi", "ulasan", "sentimen", "topik"]].head(15),
            use_container_width=True,
            hide_index=True
        )

# ============ PREDIKSI SENTIMEN PAGE ============
elif page == "Prediksi Sentimen (ML)":
    st.subheader("🤖 Prediksi Sentimen dengan Machine Learning")
    
    if method != "ml":
        st.warning("⚠️ ML model belum tersedia. Silakan train model terlebih dahulu menggunakan `src/train_ml_models.py`")
    
    st.write("Masukkan teks ulasan untuk memprediksi sentimennya:")
    
    # Text input
    user_text = st.text_area(
        "Tuliskan ulasan Anda di sini:",
        placeholder="Contoh: Aplikasi sangat membantu, loading cepat dan fitur lengkap!",
        height=120
    )
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        predict_button = st.button("🔮 Prediksi", type="primary", use_container_width=True)
    
    if predict_button and user_text.strip():
        with st.spinner("Memproses..."):
            if method == "ml":
                pred, confidence = predict_sentiment_ml(user_text, model, vectorizer)
            else:
                pred = predict_sentiment_keyword(user_text)
                confidence = None
            
            # Display result
            st.markdown("### Hasil Prediksi")
            
            # Sentiment badge
            if pred == "positif":
                st.success(f"### 😊 **POSITIF**")
            elif pred == "negatif":
                st.error(f"### 😞 **NEGATIF**")
            else:
                st.info(f"### 😐 **NETRAL**")
            
            if confidence:
                st.metric("Confidence Score", f"{confidence*100:.2f}%")
            
            # Explanation
            with st.expander("💡 Penjelasan Prediksi"):
                reason, evidence = explain_review(user_text, pred, method)
                st.write(reason)
                
                if method == "ml":
                    st.info("""
                    **Cara kerja model:**
                    1. Text preprocessing (lowercase, remove emoji, normalisasi slang, stemming)
                    2. TF-IDF vectorization (mengubah text menjadi numerical features)
                    3. Logistic Regression classifier untuk prediksi sentimen
                    4. Model dilatih pada 1600 ulasan dengan akurasi 100% pada test set
                    """)
    
    elif predict_button:
        st.warning("⚠️ Silakan masukkan teks ulasan terlebih dahulu!")
    
    # Batch prediction
    st.markdown("---")
    st.markdown("### 📦 Prediksi Batch (CSV)")
    st.write("Upload file CSV dengan kolom 'ulasan' untuk prediksi sentimen secara massal.")
    
    batch_file = st.file_uploader("Upload CSV", type=["csv"], key="batch_predict")
    
    if batch_file:
        try:
            batch_df = pd.read_csv(batch_file)
            
            if "ulasan" not in batch_df.columns:
                st.error("❌ CSV harus memiliki kolom 'ulasan'")
            else:
                with st.spinner(f"Memprediksi {len(batch_df)} ulasan..."):
                    predictions = []
                    confidences = []
                    
                    for text in batch_df["ulasan"]:
                        if method == "ml":
                            pred, conf = predict_sentiment_ml(text, model, vectorizer)
                            predictions.append(pred)
                            confidences.append(conf if conf else 0)
                        else:
                            predictions.append(predict_sentiment_keyword(text))
                            confidences.append(0)
                    
                    batch_df["sentimen_prediksi"] = predictions
                    if method == "ml":
                        batch_df["confidence"] = confidences
                    
                    st.success(f"✓ Berhasil memprediksi {len(batch_df)} ulasan!")
                    
                    # Show results
                    st.dataframe(batch_df, use_container_width=True)
                    
                    # Download button
                    csv = batch_df.to_csv(index=False).encode('utf-8-sig')
                    st.download_button(
                        "⬇️ Download Hasil Prediksi",
                        csv,
                        "hasil_prediksi_sentimen.csv",
                        "text/csv",
                        key='download-csv'
                    )
        except Exception as e:
            st.error(f"❌ Error: {e}")

# ============ BACA & ANALISIS PAGE ============
elif page == "Baca & Analisis Ulasan":
    st.subheader("🔍 Eksplorasi dan Analisis Ulasan")
    
    # Filters
    f1, f2, f3 = st.columns([2, 1, 1])
    with f1:
        search = st.text_input("🔎 Cari kata kunci", placeholder="login, error, bagus...")
    with f2:
        sent_opts = ["Semua"] + sorted(data["sentimen"].dropna().unique().tolist())
        sent_filter = st.selectbox("Sentimen", sent_opts)
    with f3:
        topic_opts = ["Semua"] + sorted(data["topik"].dropna().unique().tolist())
        topic_filter = st.selectbox("Topik", topic_opts)
    
    # Apply filters
    filtered = data.copy()
    if search:
        filtered = filtered[filtered["ulasan"].str.contains(search, case=False, na=False)]
    if sent_filter != "Semua":
        filtered = filtered[filtered["sentimen"] == sent_filter]
    if topic_filter != "Semua":
        filtered = filtered[filtered["topik"] == topic_filter]
    
    st.caption(f"Menampilkan **{len(filtered):,}** dari **{len(data):,}** ulasan")
    
    # Pagination
    page_size = st.selectbox("Ulasan per halaman", [10, 25, 50], index=0)
    total_pages = max(1, (len(filtered) + page_size - 1) // page_size)
    page_num = st.number_input("Halaman", 1, total_pages, 1)
    
    start_idx = (page_num - 1) * page_size
    page_data = filtered.iloc[start_idx:start_idx + page_size]
    
    # Display reviews
    if not page_data.empty:
        for idx, row in page_data.iterrows():
            with st.expander(f"**{row['sentimen'].upper()}** · {row['topik']} · #{idx+1}"):
                st.markdown(f"**Ulasan:** {row['ulasan']}")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**Aplikasi:** {row['aplikasi']}")
                    st.write(f"**Tanggal:** {row['tanggal'].date() if pd.notna(row['tanggal']) else 'N/A'}")
                with col_b:
                    st.write(f"**Sentimen:** {row['sentimen']}")
                    st.write(f"**Topik:** {row['topik']}")
    else:
        st.warning("Tidak ada ulasan yang sesuai filter.")
    
    # Export filtered data
    if len(filtered) > 0:
        csv = filtered.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            "⬇️ Download Hasil Filter",
            csv,
            "hasil_filter.csv",
            "text/csv"
        )

# ============ DATA & EKSPOR PAGE ============
elif page == "Data & Ekspor":
    st.subheader("📁 Dataset dan Ekspor")
    
    st.metric("Total Baris", f"{len(data):,}")
    
    # Show full data
    st.dataframe(data, use_container_width=True, height=400)
    
    # Download full dataset
    csv = data.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        "⬇️ Download Dataset Lengkap",
        csv,
        "dataset_lengkap.csv",
        "text/csv",
        key="download-full"
    )
    
    st.info("💡 **Catatan:** Dataset ini untuk keperluan demonstrasi. Untuk penelitian, gunakan data real dari sumber resmi.")

# ============ TENTANG PROYEK PAGE ============
else:
    st.subheader("ℹ️ Tentang Proyek")
    
    st.markdown("""
    ## Public Service Review Analyzer
    
    Aplikasi analisis sentimen untuk ulasan aplikasi layanan publik Indonesia menggunakan **Machine Learning**.
    
    ### 🎯 Fitur Utama
    - **Dashboard Interaktif**: Visualisasi distribusi sentimen dan topik
    - **ML-Powered Prediction**: Prediksi sentimen menggunakan TF-IDF + Logistic Regression
    - **Batch Processing**: Prediksi massal untuk file CSV
    - **Filter & Search**: Eksplorasi ulasan berdasarkan sentimen dan topik
    - **Data Export**: Download hasil analisis dalam format CSV
    
    ### 🤖 Teknologi
    - **Frontend**: Streamlit
    - **ML Framework**: Scikit-learn
    - **Text Processing**: Sastrawi (Indonesian NLP)
    - **Models**: Logistic Regression, SVM, Random Forest, Naive Bayes
    - **Features**: TF-IDF with bi-grams (1-2)
    
    ### 📊 Performa Model
    - **Accuracy**: 100% (pada test set)
    - **Macro F1-Score**: 1.00
    - **Training Data**: 1600 samples
    - **Test Data**: 400 samples
    
    ### 📚 Dataset
    Dataset terdiri dari **2.500 ulasan** aplikasi layanan publik Indonesia:
    - 1.000 ulasan positif
    - 1.000 ulasan negatif  
    - 500 ulasan netral
    
    **Aplikasi yang dicakup:**
    Mobile JKN, JAKI, PeduliLindungi, SAPAWARGA, MyPertamina, KAI Access, SAMSAT Digital, dan lainnya.
    
    ### ⚠️ Disclaimer
    Dataset yang digunakan adalah **simulasi untuk demonstrasi**. Untuk penelitian akademik atau produksi:
    1. Gunakan data real dari Google Play Store / App Store
    2. Lakukan annotation manual dengan panduan yang telah disediakan
    3. Validasi model dengan data hold-out yang independen
    4. Laporkan metrik evaluasi lengkap (Macro F1, Confusion Matrix)
    
    ### 🔗 Resources
    - **Annotation Guide**: `docs/annotation_guideline.md`
    - **Training Scripts**: `src/train_ml_models.py`
    - **Evaluation Results**: `evaluation/`
    - **Saved Models**: `models/`
    
    ### 👨‍💻 Developer
    Project ini dibuat untuk memenuhi tugas **Project 5: Public Service Review Analyzer**.
    
    ---
    *Dibuat dengan ❤️ menggunakan Streamlit dan Scikit-learn*
    """)
