# ⚡ Quick Start Guide

Panduan cepat untuk menjalankan **Public Service Review Analyzer** dalam 5 menit!

---

## 📦 Prerequisites

Yang Anda butuhkan:
- Python 3.9 atau lebih baru
- pip (Python package manager)
- 500 MB free disk space

---

## 🚀 Installation & Running (3 Steps)

### Step 1: Install Dependencies

Buka terminal/command prompt di folder project, lalu jalankan:

```bash
pip install -r requirements.txt
```

**Waktu**: ~2-3 menit (tergantung koneksi internet)

### Step 2: Run Application

```bash
streamlit run app.py
```

**Waktu**: ~10 detik

### Step 3: Open Browser

Browser akan otomatis terbuka ke:
```
http://localhost:8501
```

Jika tidak otomatis, buka browser dan ketik URL di atas.

---

## ✅ You're Done!

Aplikasi sudah running! Anda sekarang bisa:

### 📊 Dashboard Page
- Lihat statistik sentimen ulasan
- Visualisasi distribusi dan tren
- Explore sample data

### 🤖 Prediksi Sentimen
- Input text untuk prediksi real-time
- Upload CSV untuk batch prediction
- Download hasil prediksi

### 🔍 Analisis Ulasan
- Cari dan filter ulasan
- Eksplorasi berdasarkan sentimen & topik
- Export hasil filter

---

## 🎯 Test the App

### Test 1: Prediksi Single Text
1. Go to **"Prediksi Sentimen (ML)"** page
2. Input: `"Aplikasi sangat bagus dan mudah digunakan"`
3. Click **"Prediksi"**
4. Result: **POSITIF** ✅

### Test 2: Prediksi Negative Text
1. Input: `"Aplikasi lemot dan sering error"`
2. Click **"Prediksi"**
3. Result: **NEGATIF** ❌

### Test 3: Explore Dashboard
1. Go to **"Dashboard"** page
2. See pie chart & bar chart
3. Check sample data table

---

## 🛠️ Optional: Train Your Own Model

Jika ingin train model dari awal:

```bash
# Generate new dataset (optional)
python src/data_generator.py

# Train ML models (~30 seconds)
python src/train_ml_models.py
```

Models akan tersimpan di folder `models/`

---

## 📱 Access from Other Devices

Untuk akses dari HP/device lain di network yang sama:

1. Lihat output di terminal, cari **"Network URL"**:
   ```
   Network URL: http://192.168.1.100:8501
   ```

2. Buka URL tersebut di device lain

---

## 🌐 Deploy to Internet (Optional)

Untuk deploy agar bisa diakses dari mana saja:

### Option 1: Streamlit Cloud (Easiest)

1. Push code ke GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect GitHub repo
4. Click "Deploy"
5. Done! Get public URL

**Guide lengkap**: `docs/DEPLOYMENT.md`

---

## 🆘 Troubleshooting

### Problem: "Module not found"
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

### Problem: "Port already in use"
```bash
# Solution: Use different port
streamlit run app.py --server.port 8502
```

### Problem: "Cannot connect to localhost"
```bash
# Solution: Check if Streamlit is running
# Look for message: "You can now view your Streamlit app in your browser"
```

### Problem: "ML model not loading"
```bash
# Solution: Train models first
python src/train_ml_models.py
```

---

## 📚 Next Steps

Setelah aplikasi running:

1. **Read Documentation**: `README.md` - Complete project documentation
2. **Check Project Summary**: `docs/PROJECT_SUMMARY.md` - Untuk presentasi
3. **Learn Deployment**: `docs/DEPLOYMENT.md` - Deploy ke public URL
4. **Understand Code**: Explore `src/` folder
5. **Customize**: Modify UI, add features, etc.

---

## 💡 Tips

- **Faster loading**: Models di-cache, reload page untuk clear cache
- **Better predictions**: Train dengan data real untuk hasil lebih akurat
- **Customization**: Edit `app.py` untuk custom UI/features
- **Performance**: Use lighter models untuk deployment (Logistic Regression recommended)

---

## 📞 Need Help?

- **Documentation**: Check `README.md` dan `docs/`
- **Issues**: Create issue di GitHub repository
- **Questions**: Contact via email atau discussion forum

---

## 🎉 That's It!

Project Anda sudah running dalam 5 menit!

**Next**: Explore features, customize, dan deploy ke public URL!

---

**Made with ❤️ for Indonesian Public Services**

⭐ **If you find this helpful, give it a star on GitHub!**
