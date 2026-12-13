# 🚀 Deployment Guide

Panduan lengkap untuk deploy **Public Service Review Analyzer** ke berbagai platform cloud.

## 📋 Table of Contents
- [Streamlit Cloud (Recommended)](#streamlit-cloud)
- [Hugging Face Spaces](#hugging-face-spaces)
- [Heroku](#heroku)
- [Railway](#railway)
- [Google Cloud Platform](#google-cloud-platform)

---

## 🎈 Streamlit Cloud (Recommended)

**Pros:**
- ✅ Gratis untuk public apps
- ✅ Terintegrasi langsung dengan GitHub
- ✅ Auto-deploy on git push
- ✅ Mudah setup dan maintenance

**Cons:**
- ❌ Resource terbatas pada free tier
- ❌ Hanya untuk Streamlit apps

### Step-by-Step Deployment

#### 1. Prepare Repository

```bash
# Pastikan semua files sudah di commit
git add .
git commit -m "Ready for deployment"
git push origin main
```

#### 2. Deploy to Streamlit Cloud

1. **Buka** [share.streamlit.io](https://share.streamlit.io)
2. **Sign in** dengan GitHub account
3. **Click** "New app"
4. **Pilih repository**: `Public_Service_Review_Analyzer`
5. **Set main file**: `app.py`
6. **Advanced settings** (optional):
   - Python version: `3.9`
   - Secrets: (jika diperlukan)
7. **Click** "Deploy!"

#### 3. Wait for Deployment

Deployment biasanya memakan waktu 2-5 menit. Anda akan mendapatkan URL seperti:
```
https://your-username-public-service-analyzer.streamlit.app
```

#### 4. Update README (Optional)

Tambahkan badge deployment di README.md:
```markdown
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-url.streamlit.app)
```

### Troubleshooting Streamlit Cloud

**Problem: Module not found**
```
Solution: Pastikan semua dependencies ada di requirements.txt
```

**Problem: App takes too long to load**
```
Solution: 
1. Reduce model size
2. Use @st.cache_resource for heavy operations
3. Optimize data loading
```

**Problem: Memory limit exceeded**
```
Solution:
1. Upgrade ke Streamlit Cloud Pro
2. Reduce dataset size
3. Use efficient data structures (pandas → polars)
```

---

## 🤗 Hugging Face Spaces

**Pros:**
- ✅ Gratis dengan generous limits
- ✅ Support untuk ML models
- ✅ Community visibility
- ✅ GPU support (paid)

**Cons:**
- ❌ Slightly more complex setup

### Step-by-Step Deployment

#### 1. Install Hugging Face CLI

```bash
pip install huggingface_hub
huggingface-cli login
```

#### 2. Create Space

```bash
# Create new space
huggingface-cli repo create \
  --type space \
  --space_sdk streamlit \
  public-service-analyzer
```

#### 3. Configure Space

Create `README.md` di root dengan frontmatter:

```markdown
---
title: Public Service Review Analyzer
emoji: 📊
colorFrom: blue
colorTo: purple
sdk: streamlit
sdk_version: "1.32.0"
app_file: app.py
pinned: false
---

# Public Service Review Analyzer
...
```

#### 4. Push to Hugging Face

```bash
# Add remote
git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/public-service-analyzer

# Push
git push hf main
```

#### 5. Access Your App

```
https://huggingface.co/spaces/YOUR_USERNAME/public-service-analyzer
```

### Hugging Face Tips

**Use GPU (Paid)**
```yaml
# Add to README.md frontmatter
hardware: gpu-t4-small
```

**Add Secrets**
```bash
# In Space settings
HF_TOKEN=your_token_here
API_KEY=your_api_key
```

---

## 🚂 Railway

**Pros:**
- ✅ Gratis $5/month credit
- ✅ Support berbagai frameworks
- ✅ Easy scaling

**Cons:**
- ❌ Credit card required (even for free tier)

### Step-by-Step Deployment

#### 1. Create railway.json

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "streamlit run app.py --server.port $PORT --server.address 0.0.0.0",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

#### 2. Deploy via Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize
railway init

# Deploy
railway up
```

#### 3. Configure Environment

```bash
# Set Python version
railway variables set PYTHON_VERSION=3.9

# Add custom variables if needed
railway variables set MODEL_PATH=models/
```

---

## 📦 Heroku (Alternative)

**Note:** Heroku menghapus free tier sejak November 2022. Gunakan alternatif lain.

---

## ☁️ Google Cloud Platform

**Pros:**
- ✅ Professional-grade infrastructure
- ✅ $300 free credit untuk new users
- ✅ Scalable

**Cons:**
- ❌ Kompleks untuk beginners
- ❌ Butuh credit card

### Deploy to Google Cloud Run

#### 1. Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app files
COPY . .

# Expose port
EXPOSE 8080

# Run streamlit
CMD streamlit run app.py \
    --server.port 8080 \
    --server.address 0.0.0.0 \
    --server.headless true
```

#### 2. Build and Deploy

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build image
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/review-analyzer

# Deploy to Cloud Run
gcloud run deploy review-analyzer \
  --image gcr.io/YOUR_PROJECT_ID/review-analyzer \
  --platform managed \
  --region asia-southeast2 \
  --allow-unauthenticated \
  --memory 2Gi
```

---

## 🔒 Security Best Practices

### 1. Environment Variables

**Never commit secrets to Git!**

```python
# Use environment variables for sensitive data
import os

API_KEY = os.getenv('API_KEY')
DB_PASSWORD = os.getenv('DB_PASSWORD')
```

### 2. HTTPS Only

Pastikan deployment menggunakan HTTPS (biasanya sudah default).

### 3. Rate Limiting

Implementasi rate limiting untuk prevent abuse:

```python
import streamlit as st
from datetime import datetime, timedelta

# Simple rate limiting
if 'last_request' not in st.session_state:
    st.session_state.last_request = datetime.now()

time_diff = datetime.now() - st.session_state.last_request
if time_diff < timedelta(seconds=1):
    st.warning("Please wait a moment before making another request.")
    st.stop()

st.session_state.last_request = datetime.now()
```

### 4. Input Validation

Selalu validasi input dari user:

```python
def validate_text(text, max_length=5000):
    if not text or len(text.strip()) == 0:
        raise ValueError("Text cannot be empty")
    
    if len(text) > max_length:
        raise ValueError(f"Text too long (max {max_length} chars)")
    
    return text.strip()
```

---

## 📊 Performance Optimization

### 1. Caching

```python
@st.cache_data
def load_data():
    return pd.read_csv('data/reviews.csv')

@st.cache_resource
def load_model():
    with open('models/model.pkl', 'rb') as f:
        return pickle.load(f)
```

### 2. Lazy Loading

Load model hanya saat dibutuhkan:

```python
if 'model' not in st.session_state:
    st.session_state.model = load_model()
```

### 3. Reduce Model Size

```python
# Use lighter models for deployment
# Option 1: Reduce features
vectorizer = TfidfVectorizer(max_features=1000)  # Instead of 5000

# Option 2: Use simpler models
model = LogisticRegression()  # Instead of ensemble methods
```

### 4. Compress Data

```python
# Save with compression
df.to_csv('data.csv.gz', compression='gzip')

# Load compressed data
df = pd.read_csv('data.csv.gz', compression='gzip')
```

---

## 🧪 Testing Before Deployment

### 1. Local Testing

```bash
# Test dengan production settings
streamlit run app.py \
  --server.headless true \
  --server.port 8501 \
  --server.address 0.0.0.0
```

### 2. Load Testing

Gunakan tools seperti Locust:

```python
# locustfile.py
from locust import HttpUser, task, between

class StreamlitUser(HttpUser):
    wait_time = between(1, 5)
    
    @task
    def index(self):
        self.client.get("/")
    
    @task
    def predict(self):
        self.client.post("/predict", json={
            "text": "Aplikasi bagus"
        })
```

```bash
locust -f locustfile.py --host=http://localhost:8501
```

---

## 📈 Monitoring

### 1. Streamlit Cloud Analytics

Built-in analytics di Streamlit Cloud dashboard:
- Page views
- Unique visitors
- Geographic distribution
- Error logs

### 2. Google Analytics (Optional)

Tambahkan tracking code di `app.py`:

```python
import streamlit.components.v1 as components

# Google Analytics
GA_TRACKING_ID = "UA-XXXXXXXXX-X"

ga_code = f"""
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_TRACKING_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA_TRACKING_ID}');
</script>
"""

components.html(ga_code, height=0)
```

### 3. Error Tracking with Sentry

```bash
pip install sentry-sdk
```

```python
import sentry_sdk

sentry_sdk.init(
    dsn="YOUR_SENTRY_DSN",
    traces_sample_rate=1.0
)
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Streamlit Cloud

on:
  push:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest
    
    - name: Run tests
      run: pytest tests/
    
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
    - name: Trigger Streamlit Cloud deployment
      run: echo "Deployment triggered automatically"
```

---

## 🆘 Common Issues & Solutions

### Issue: "Cannot connect to Streamlit server"

**Solution:**
```bash
# Check if port is already in use
netstat -ano | findstr :8501

# Kill process if needed (Windows)
taskkill /PID <PID> /F

# Try different port
streamlit run app.py --server.port 8502
```

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Verify all packages installed
pip install -r requirements.txt --upgrade

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"
```

### Issue: "Memory Error"

**Solution:**
```python
# Reduce data size
df = df.sample(frac=0.5)  # Use 50% of data

# Use chunking for large files
for chunk in pd.read_csv('large_file.csv', chunksize=1000):
    process(chunk)
```

---

## 📞 Support

Jika menemukan masalah saat deployment:

1. **Check logs** di platform dashboard
2. **Search dokumentasi** platform yang digunakan
3. **Ask community**: 
   - [Streamlit Forum](https://discuss.streamlit.io/)
   - [Stack Overflow](https://stackoverflow.com/questions/tagged/streamlit)
4. **Create issue** di GitHub repository

---

## ✅ Post-Deployment Checklist

- [ ] App dapat diakses via public URL
- [ ] Semua fitur berfungsi dengan baik
- [ ] Model loading berhasil
- [ ] Data visualization tampil dengan benar
- [ ] File upload & download berfungsi
- [ ] Responsive di mobile devices
- [ ] Error handling bekerja dengan baik
- [ ] Performance acceptable (< 5s load time)
- [ ] Security best practices diterapkan
- [ ] Analytics & monitoring setup
- [ ] README updated dengan deployment URL
- [ ] Demo video / screenshots tersedia

---

**Happy Deploying! 🚀**

Jika panduan ini membantu, jangan lupa ⭐ star repository di GitHub!
