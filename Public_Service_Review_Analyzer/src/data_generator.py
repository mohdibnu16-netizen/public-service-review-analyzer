"""
Generator untuk membuat dataset ulasan yang lebih realistis
Untuk production, replace dengan data real dari Kaggle/Google Play Store
"""
import pandas as pd
import random
from datetime import datetime, timedelta

# Template ulasan positif
POSITIVE_REVIEWS = [
    "Aplikasi sangat membantu, proses pendaftaran cepat dan mudah. Terima kasih!",
    "Mantap, sekarang bisa cek tagihan langsung dari HP. Sangat berguna.",
    "Pelayanannya baik, petugasnya ramah dan responsif. Puas dengan aplikasi ini.",
    "Update terbaru sudah lancar, tidak lemot lagi. Good job tim developer!",
    "Fitur lengkap dan user interface-nya simpel, mudah dipahami.",
    "Aplikasi ini sangat memudahkan urusan administrasi. Recommended!",
    "Loading cepat, tidak ada bug. Mantap jiwa!",
    "Terima kasih sudah membuat aplikasi yang user-friendly.",
    "Sangat membantu untuk cek status permohonan. Aplikasi bagus!",
    "Interface-nya menarik dan mudah digunakan. Sukses terus!",
    "Proses verifikasi data cepat sekali, tidak ribet.",
    "Aplikasi keren, fitur pembayaran online nya lancar jaya.",
    "Update rutin dan selalu ada perbaikan. Bagus!",
    "Sudah pakai 6 bulan, lancar terus tanpa masalah.",
    "Notifikasi real-time sangat membantu. Aplikasi bagus!",
    "Desain aplikasi modern dan responsif. Suka banget!",
    "Customer service responsif, masalah cepat selesai.",
    "Aplikasi ringan, tidak makan banyak storage HP.",
    "Fitur pencarian data sangat cepat dan akurat.",
    "Registrasi mudah, verifikasi cepat. Perfect!",
    "Aplikasi stabil, jarang crash. Bagus sekali!",
    "Bisa akses 24/7, sangat fleksibel. Mantap!",
    "Data tersimpan dengan aman, security bagus.",
    "Aplikasi ini menghemat waktu saya. Terima kasih!",
    "Fitur-fiturnya praktis dan sangat berguna.",
    "Tidak ada iklan mengganggu. Aplikasi profesional!",
    "Update terbaru menambahkan fitur yang saya butuhkan.",
    "Proses login cepat dengan fingerprint. Canggih!",
    "Aplikasi ini memang benar-benar membantu masyarakat.",
    "Dashboard nya informatif dan mudah dibaca.",
    "Bisa dipakai offline untuk beberapa fitur. Bagus!",
    "Tracking status pengajuan real-time. Sangat membantu!",
    "Aplikasi ini professional dan terpercaya.",
    "Fitur reminder sangat membantu agar tidak telat bayar.",
    "Integrasi dengan bank lancar, pembayaran mudah.",
    "Sudah update ke versi baru, makin bagus!",
    "Aplikasi ini worth it, sangat berguna.",
    "Petugas support sangat helpful dan cepat tanggap.",
    "Fitur chat dengan admin sangat membantu.",
    "Data history lengkap dan mudah diakses.",
]

NEGATIVE_REVIEWS = [
    "Aplikasi error terus, gagal login padahal password sudah benar. Mengecewakan.",
    "Lemot banget loadingnya, sudah tunggu 10 menit masih stuck di halaman awal.",
    "Data saya tidak muncul, padahal sudah terdaftar. Tolong diperbaiki!",
    "Fitur pembayaran tidak berfungsi, selalu muncul pesan 'transaksi gagal'.",
    "Customer service tidak responsif, komplain sudah seminggu tidak ada balasan.",
    "Aplikasi crash terus setelah update terbaru. Minta rollback!",
    "OTP tidak masuk-masuk, sudah coba berkali-kali tetap gagal.",
    "Interface membingungkan, susah cari menu yang dibutuhkan.",
    "Loading lama sekali, bikin frustasi. Perbaiki server!",
    "Aplikasi tiba-tiba keluar sendiri, data yang diisi hilang semua.",
    "Tidak bisa upload dokumen, selalu gagal. Sangat mengganggu!",
    "Fitur pencarian tidak akurat, hasilnya tidak sesuai.",
    "Verifikasi data lama sekali, sudah 2 minggu belum selesai.",
    "Aplikasi lemot dan sering hang. Tolong diperbaiki!",
    "Login susah, harus coba berkali-kali baru berhasil.",
    "Update malah bikin aplikasi tambah error. Kecewa!",
    "Data pribadi tidak bisa diubah, fitur edit tidak jalan.",
    "Notifikasi tidak muncul, jadi telat bayar tagihan.",
    "Aplikasi berat, bikin HP panas dan boros baterai.",
    "Proses pendaftaran ribet dan lama. Tidak user-friendly.",
    "Server maintenance terus, kapan bisa dipakai normal?",
    "Aplikasi tidak bisa dibuka, hanya muncul layar putih.",
    "Fitur download dokumen error, file tidak tersimpan.",
    "Layout berantakan setelah update. Mohon diperbaiki!",
    "Data history hilang setelah update aplikasi.",
    "Tombol submit tidak berfungsi, tidak bisa kirim formulir.",
    "Aplikasi force close terus, sudah reinstall tetap sama.",
    "Fitur chat admin tidak aktif, tidak ada yang balas.",
    "Pembayaran online sering gagal, harus coba berkali-kali.",
    "Verifikasi wajah tidak berfungsi dengan baik.",
    "Aplikasi tidak kompatibel dengan HP saya, tidak bisa diinstall.",
    "Zoom tidak berfungsi, teks terlalu kecil tidak terbaca.",
    "Aplikasi keluar sendiri saat sedang isi formulir penting.",
    "Data tidak sinkron antara web dan mobile app.",
    "Fitur biometrik sering gagal deteksi.",
    "Loading circle muter-muter terus, tidak jalan-jalan.",
    "Aplikasi ini bikin HP saya jadi lambat.",
    "Tidak ada opsi untuk hubungi customer service langsung.",
    "Aplikasi butuh space terlalu besar, boros storage.",
    "Update wajib tapi file size-nya gede banget.",
]

NEUTRAL_REVIEWS = [
    "Bagaimana cara mengubah data KTP di aplikasi?",
    "Aplikasi ini bisa digunakan untuk cek saldo juga tidak ya?",
    "Update: masalah sudah selesai setelah reinstall aplikasi.",
    "Fiturnya sudah cukup bagus, tapi akan lebih baik kalau ada notifikasi push.",
    "Aplikasi lumayan, ada yang bagus ada yang perlu diperbaiki.",
    "Tolong tambahkan fitur dark mode agar lebih nyaman di malam hari.",
    "Saran: tambahkan tutorial penggunaan untuk pengguna baru.",
    "Kapan ada update untuk fitur pelacakan real-time?",
    "Aplikasi standar, tidak ada yang istimewa tapi cukup untuk kebutuhan dasar.",
    "Bagaimana cara menghubungi customer service?",
    "Aplikasi ini gratis atau berbayar?",
    "Mohon info jadwal maintenance server.",
    "Apakah data saya aman di aplikasi ini?",
    "Bisakah digunakan tanpa koneksi internet?",
    "Saya lupa password, bagaimana cara reset?",
    "Info: versi terbaru sudah tersedia di Play Store.",
    "Aplikasi cukup memadai untuk kebutuhan sehari-hari.",
    "Fitur dasar sudah ada, tapi masih bisa ditambahkan banyak hal.",
    "Bagaimana cara menghubungkan dengan akun bank?",
    "Apakah bisa digunakan untuk beberapa akun sekaligus?",
    "Tolong perjelas syarat dan ketentuan penggunaan.",
    "Aplikasi biasa saja, tidak terlalu special.",
    "Butuh panduan lebih detail untuk fitur-fitur tertentu.",
    "Kapan rilis update berikutnya?",
    "Mohon tambahkan fitur export data ke PDF.",
    "Aplikasi cukup stabil, namun bisa lebih ditingkatkan.",
    "Bagaimana cara menghapus akun dari aplikasi?",
    "Tolong sediakan versi web desktop juga.",
    "Fitur yang ada sudah cukup, tapi UX bisa diperbaiki.",
    "Aplikasi ini cocok untuk siapa saja?",
]

# Aplikasi layanan publik populer di Indonesia
APPS = [
    "Mobile JKN",
    "JAKI (Jakarta Kini)",
    "PeduliLindungi",
    "SAPAWARGA",
    "MyPertamina",
    "KAI Access",
    "SAMSAT Digital",
    "SiCepat",
    "SIPLAH",
    "e-HAC Indonesia"
]

def generate_realistic_dataset(n_samples=2500):
    """
    Generate dataset ulasan yang lebih realistis
    
    Parameters:
    - n_samples: jumlah total ulasan (default 2500)
    
    Returns:
    - DataFrame dengan kolom: tanggal, aplikasi, ulasan, sentimen
    """
    data = []
    
    # Distribusi: 40% positif, 40% negatif, 20% netral (lebih realistis)
    n_positive = int(n_samples * 0.40)
    n_negative = int(n_samples * 0.40)
    n_neutral = n_samples - n_positive - n_negative
    
    # Generate tanggal random dalam 1 tahun terakhir
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    def random_date():
        delta = end_date - start_date
        random_days = random.randint(0, delta.days)
        return start_date + timedelta(days=random_days)
    
    # Generate positive reviews
    for _ in range(n_positive):
        review = random.choice(POSITIVE_REVIEWS)
        # Add variation
        if random.random() > 0.7:
            review = review + " " + random.choice(["👍", "⭐⭐⭐⭐⭐", "😊", ""])
        
        data.append({
            'tanggal': random_date(),
            'aplikasi': random.choice(APPS),
            'ulasan': review,
            'sentimen': 'positif'
        })
    
    # Generate negative reviews
    for _ in range(n_negative):
        review = random.choice(NEGATIVE_REVIEWS)
        # Add variation
        if random.random() > 0.7:
            review = review + " " + random.choice(["😡", "😤", "⭐", ""])
        
        data.append({
            'tanggal': random_date(),
            'aplikasi': random.choice(APPS),
            'ulasan': review,
            'sentimen': 'negatif'
        })
    
    # Generate neutral reviews
    for _ in range(n_neutral):
        review = random.choice(NEUTRAL_REVIEWS)
        
        data.append({
            'tanggal': random_date(),
            'aplikasi': random.choice(APPS),
            'ulasan': review,
            'sentimen': 'netral'
        })
    
    # Shuffle data
    random.shuffle(data)
    
    df = pd.DataFrame(data)
    df = df.sort_values('tanggal', ascending=False).reset_index(drop=True)
    
    return df

if __name__ == "__main__":
    from pathlib import Path
    print("Generating realistic dataset...")
    df = generate_realistic_dataset(2500)
    
    output_path = Path(__file__).parent.parent / "data" / "reviews.csv"
    df.to_csv(output_path, index=False)
    
    print(f"✓ Dataset generated: {len(df)} reviews")
    print(f"✓ Saved to: {output_path}")
    print("\nDistribution:")
    print(df['sentimen'].value_counts())
    print("\nSample reviews:")
    print(df.head(10))
    
    print("\n" + "="*60)
    print("CATATAN PENTING:")
    print("Dataset ini masih SIMULASI untuk testing.")
    print("Untuk production, replace dengan data REAL dari:")
    print("- Kaggle: Mobile JKN Play Store Reviews")
    print("- Mendeley: IGAR Indonesian Government App Review")
    print("- Google Play Store scraping (dengan izin)")
    print("="*60)
