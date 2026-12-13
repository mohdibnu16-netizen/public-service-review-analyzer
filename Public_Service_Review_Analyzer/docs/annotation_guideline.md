# Panduan Anotasi Sentimen Ulasan Layanan Publik

## 1. Tujuan Anotasi
Dokumen ini adalah panduan untuk memberi label sentimen pada ulasan aplikasi layanan publik Indonesia. Label yang diberikan akan digunakan untuk melatih model machine learning dalam mengklasifikasikan sentimen secara otomatis.

## 2. Kategori Sentimen

### 2.1 Positif
Ulasan yang menunjukkan **kepuasan, apresiasi, atau pengalaman baik** pengguna terhadap aplikasi atau layanan.

**Kriteria:**
- Memuji fitur, performa, atau kemudahan aplikasi
- Menyatakan terima kasih atau kepuasan
- Memberikan rating tinggi dengan alasan yang jelas
- Menunjukkan keberhasilan dalam menggunakan layanan
- Memberikan rekomendasi positif

**Contoh:**
```
✅ "Aplikasi sangat membantu, proses pendaftaran cepat dan mudah. Terima kasih!"
✅ "Mantap, sekarang bisa cek tagihan BPJS langsung dari HP. Sangat berguna."
✅ "Pelayanannya baik, petugasnya ramah dan responsif. Puas dengan aplikasi ini."
✅ "Update terbaru sudah lancar, tidak lemot lagi. Good job tim developer!"
✅ "Fitur lengkap dan user interface-nya simpel, mudah dipahami."
```

### 2.2 Negatif
Ulasan yang menunjukkan **ketidakpuasan, keluhan, kritik, atau pengalaman buruk** pengguna.

**Kriteria:**
- Melaporkan error, bug, atau crash aplikasi
- Mengeluhkan kecepatan atau performa aplikasi
- Menyatakan kesulitan dalam menggunakan fitur
- Mengkritik pelayanan atau respon petugas
- Menyatakan kekecewaan atau frustrasi
- Memberikan rating rendah dengan alasan jelas

**Contoh:**
```
❌ "Aplikasi error terus, gagal login padahal password sudah benar. Mengecewakan."
❌ "Lemot banget loadingnya, sudah tunggu 10 menit masih stuck di halaman awal."
❌ "Data saya tidak muncul, padahal sudah terdaftar. Tolong diperbaiki!"
❌ "Fitur pembayaran tidak berfungsi, selalu muncul pesan 'transaksi gagal'."
❌ "Customer service tidak responsif, komplain sudah seminggu tidak ada balasan."
```

### 2.3 Netral
Ulasan yang **tidak menunjukkan sentimen jelas**, bersifat informatif, bertanya, atau mencampur sentimen positif dan negatif secara seimbang.

**Kriteria:**
- Hanya bertanya tanpa keluhan atau pujian
- Memberikan saran konstruktif tanpa emosi negatif
- Menyatakan fakta atau informasi tanpa opini
- Mencampur pujian dan kritik secara berimbang
- Konfirmasi atau update status

**Contoh:**
```
⚪ "Bagaimana cara mengubah data KTP di aplikasi?"
⚪ "Aplikasi ini bisa digunakan untuk cek saldo juga tidak ya?"
⚪ "Update: masalah sudah selesai setelah reinstall aplikasi."
⚪ "Fiturnya sudah cukup bagus, tapi akan lebih baik kalau ada notifikasi push."
⚪ "Aplikasi lumayan, ada yang bagus ada yang perlu diperbaiki."
```

## 3. Kasus-Kasus Sulit (Edge Cases)

### 3.1 Sarkasme dan Ironi
**Perhatikan konteks!** Kalimat yang terlihat positif bisa jadi sarkasme.

```
🔄 "Wah mantap, sudah 3 hari aplikasi error terus. Bagus sekali!" → NEGATIF
🔄 "Terima kasih ya, data saya hilang semua gara-gara update ini." → NEGATIF
🔄 "Keren banget nih aplikasi, bikin HP saya hang mulu." → NEGATIF
```

**Cara mengenali:**
- Kata positif diikuti keluhan/masalah
- Nada berlebihan yang tidak wajar
- Konteks kalimat menunjukkan kekecewaan

### 3.2 Negasi
Negasi (tidak, belum, bukan, jangan) **mengubah makna** kalimat.

```
✅ "Aplikasi tidak lambat, sangat cepat malah!" → POSITIF
❌ "Aplikasi tidak bagus, banyak bug." → NEGATIF
⚪ "Saya tidak tahu cara menggunakannya." → NETRAL (pertanyaan)
```

### 3.3 Sentimen Campuran
Jika ulasan mengandung **positif DAN negatif**, tentukan mana yang **dominan**.

```
❌ "Fiturnya bagus, TAPI aplikasi sering error dan lambat." → NEGATIF (keluhan lebih kuat)
✅ "Ada sedikit lag, TAPI secara keseluruhan aplikasi sudah bagus." → POSITIF (pujian lebih kuat)
⚪ "Aplikasi lumayan, ada yang bagus ada yang kurang." → NETRAL (berimbang)
```

**Panduan:**
- Hitung jumlah aspek positif vs negatif
- Perhatikan kata penekanan (tapi, namun, sangat, sekali)
- Lihat kesimpulan atau nada akhir ulasan

### 3.4 Keluhan dengan Harapan
Keluhan yang disertai harapan perbaikan tetap **NEGATIF**, kecuali tone-nya konstruktif.

```
❌ "Aplikasi lemot, tolong diperbaiki!" → NEGATIF
❌ "Sudah update masih error, kapan beres ini?" → NEGATIF
⚪ "Saran: tambahkan fitur dark mode agar lebih nyaman." → NETRAL (saran konstruktif)
```

### 3.5 Pertanyaan Retoris
Pertanyaan yang sebenarnya berisi keluhan atau kritik.

```
❌ "Kapan nih aplikasi bisa normal? Sudah 2 minggu error terus!" → NEGATIF
❌ "Buat apa ada fitur ini kalau tidak berfungsi?" → NEGATIF
⚪ "Aplikasi ini bisa untuk daftar vaksin juga?" → NETRAL (pertanyaan murni)
```

### 3.6 Ulasan Sangat Singkat
Ulasan 1-3 kata perlu konteks dari emoji atau rating.

```
✅ "Bagus" → POSITIF
✅ "Mantap 👍" → POSITIF
❌ "Jelek" → NEGATIF
❌ "Payah!" → NEGATIF
⚪ "Oke" → NETRAL
⚪ "Biasa aja" → NETRAL
```

### 3.7 Bahasa Gaul dan Typo
Pahami maksud ulasan meskipun ada typo atau bahasa informal.

```
✅ "Apk nya keren bgt gaa ada lag" → POSITIF (aplikasinya keren banget, tidak ada lag)
❌ "Aplksi ini bkn nya bgs malh mlh eror trus" → NEGATIF (aplikasi ini bukannya bagus malah error terus)
⚪ "Gmn caranya daftar akun bru?" → NETRAL (bagaimana caranya daftar akun baru?)
```

## 4. Proses Anotasi

### Langkah-langkah:
1. **Baca ulasan secara lengkap** - Jangan langsung beri label setelah membaca beberapa kata pertama
2. **Identifikasi kata kunci** - Cari kata-kata yang menunjukkan sentimen (bagus, buruk, puas, kecewa, dll)
3. **Perhatikan konteks** - Pastikan tidak ada negasi, sarkasme, atau ironi
4. **Tentukan dominan** - Jika campuran, pilih sentimen yang lebih kuat
5. **Beri label** - Pilih salah satu: positif, negatif, atau netral
6. **Verifikasi** - Baca ulang untuk memastikan label sudah tepat

### Tips:
- **Jika ragu**, baca ulang dengan fokus pada **tone** dan **kesimpulan** akhir ulasan
- **Jangan terpengaruh rating** - Rating bisa tidak sesuai dengan isi ulasan
- **Konsisten** - Gunakan kriteria yang sama untuk semua ulasan
- **Diskusi** - Jika masih ragu, diskusikan dengan anotator lain

## 5. Metrik Kualitas Anotasi

### Inter-Annotator Agreement (IAA)
Untuk memastikan konsistensi, minimal **2-3 anotator** harus memberi label pada subset data yang sama (10-20% dari total data).

**Target:**
- **Cohen's Kappa ≥ 0.60** (substantial agreement)
- **Percentage Agreement ≥ 75%**

Jika IAA rendah:
1. Review ulasan yang tidak sepakat
2. Diskusikan dan perbaiki guideline
3. Lakukan re-annotasi jika perlu

### Validasi Label
Lakukan **quality check** secara berkala:
- Sample random 50-100 ulasan per batch
- Validasi ulang labelnya
- Hitung error rate (target < 5%)

## 6. Checklist Anotator

Sebelum mulai anotasi, pastikan:
- [ ] Sudah membaca dan memahami guideline ini
- [ ] Memahami perbedaan positif, negatif, dan netral
- [ ] Tahu cara menangani edge cases
- [ ] Siap mencatat ulasan yang sulit/meragukan
- [ ] Punya akses ke file dataset dan tools anotasi

Selama anotasi:
- [ ] Baca setiap ulasan dengan teliti
- [ ] Perhatikan konteks dan tone
- [ ] Konsisten dengan kriteria yang sudah ditetapkan
- [ ] Catat ulasan yang membingungkan untuk didiskusikan

Setelah anotasi:
- [ ] Lakukan self-review pada sample acak
- [ ] Diskusikan kasus sulit dengan tim
- [ ] Hitung IAA jika anotasi dilakukan bersama tim
- [ ] Submit hasil dengan dokumentasi lengkap

## 7. Contoh Latihan

Berikut contoh untuk latihan sebelum melakukan anotasi:

| No | Ulasan | Label | Alasan |
|----|--------|-------|--------|
| 1 | "Aplikasi sangat membantu, prosesnya cepat sekali!" | Positif | Pujian jelas tentang kegunaan dan performa |
| 2 | "Aplikasi error terus, tidak bisa digunakan!" | Negatif | Keluhan kuat tentang error yang mengganggu |
| 3 | "Bagaimana cara reset password?" | Netral | Pertanyaan teknis tanpa sentimen |
| 4 | "Mantap sekali, 3 hari aplikasi crash terus!" | Negatif | Sarkasme - kata positif tapi konteks negatif |
| 5 | "Fiturnya oke, tapi loadingnya lama banget" | Negatif | Campuran, tapi keluhan lebih dominan |
| 6 | "Aplikasi lumayan, bisa untuk cek tagihan" | Positif | Menyatakan kegunaan dengan tone cukup puas |
| 7 | "Sudah update masih sama aja, kapan beres?" | Negatif | Keluhan + pertanyaan retoris |
| 8 | "Tolong tambahkan fitur notifikasi" | Netral | Saran konstruktif tanpa keluhan kuat |
| 9 | "Aplikasi tidak lemot, malah sangat cepat!" | Positif | Negasi ganda = positif |
| 10 | "Wah keren aplikasinya, sangat lambat!" | Negatif | Sarkasme - kontradiksi antara keren dan lambat |

---

## 8. Referensi

- Liu, B. (2012). *Sentiment Analysis and Opinion Mining*. Morgan & Claypool Publishers.
- Taboada, M., et al. (2011). Lexicon-based methods for sentiment analysis. *Computational Linguistics*, 37(2), 267-307.
- Mohammad, S. M. (2016). Sentiment analysis: Detecting valence, emotions, and other affectual states from text. *Emotion Measurement*, 201-237.

---

**Versi:** 1.0  
**Tanggal:** Desember 2026  
**Penulis:** Tim Public Service Review Analyzer  
**Kontak:** Untuk pertanyaan atau klarifikasi, hubungi koordinator anotasi.
