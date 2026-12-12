# Public Service Review Analyzer

Dashboard Streamlit untuk membaca dan menganalisis sentimen ulasan aplikasi layanan publik Indonesia.

## Fitur
- Dashboard total ulasan positif, negatif, dan label lainnya.
- Grafik distribusi sentimen, topik, dan tren berdasarkan tanggal.
- Pencarian ulasan serta filter sentimen/topik.
- Fitur **Baca & Analisis Ulasan** untuk membuka ulasan satu per satu, melihat alasan pembacaan, kata indikator, tanggal, aplikasi, dan topik.
- Unggah dataset CSV dan unduh seluruh data atau hasil filter.
- Dataset bawaan berisi 2.000 ulasan simulasi: 1.000 positif dan 1.000 negatif.

## Penting tentang dataset
Seluruh 2.000 baris bawaan adalah **data simulasi untuk demonstrasi dan pengujian aplikasi**, bukan ulasan asli dari masyarakat. Jangan gunakan atau laporkan data ini sebagai hasil survei/penelitian. Untuk penelitian, ganti dengan data asli yang diperoleh secara sah dan lakukan validasi label.

## Menjalankan di Windows + VS Code
1. Ekstrak ZIP.
2. Buka folder `Public_Service_Review_Analyzer` di VS Code.
3. Pilih Terminal → New Terminal.
4. Buat virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Aktifkan:
   ```powershell
   .venv\\Scripts\\activate
   ```
6. Instal library:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
7. Jalankan:
   ```powershell
   streamlit run app.py
   ```
8. Buka `http://localhost:8501` jika browser tidak terbuka otomatis.

## Format CSV untuk data sendiri
Kolom wajib: `ulasan`.
Kolom opsional: `tanggal`, `aplikasi`, `sentimen`, `sumber_data`.
Label sentimen yang dikenali: `positif`, `negatif`, `netral`.

## Batasan
Analisis alasan per ulasan saat ini menggunakan pencocokan kata kunci sederhana. Sistem belum memahami konteks, ironi/sarkasme, dan negasi kompleks seperti model bahasa. Untuk hasil akademik, anotasi manual dan evaluasi model tetap diperlukan.
