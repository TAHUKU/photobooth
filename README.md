# 📸 Python Photobooth Studio

Aplikasi **Photobooth** berbasis desktop modern dengan tampilan **CustomTkinter**, ditenagai **OpenCV** untuk pengolahan kamera, dan terintegrasi dengan **Google Drive API** untuk unggah foto otomatis ke cloud. Dilengkapi berbagai **bingkai foto** keren, pengaturan timer, burst mode, serta galeri & tempat sampah bawaan.

---

## ✨ Fitur Lengkap

| Fitur | Keterangan |
|-------|-----------|
| 🎥 **Live Camera Preview** | Tampilan kamera *real-time* dengan opsi mirror (selfie mode) |
| 🖼️ **5 Bingkai Foto** | Klasik, Vintage, Neon, Film, Emas — digenerate otomatis |
| ⏱ **Timer Countdown** | 0s (instan), 3s, 5s, atau 10s sebelum menjepret |
| 📸 **Burst Mode** | Ambil 1, 3, 5, atau 10 foto beruntun |
| 💡 **Flash Layar** | Efek flash putih saat pengambilan foto |
| 🔲 **Grid Overlay** | Garis bantu rule-of-thirds di viewfinder |
| 🔄 **Mirror Mode** | Balik horizontal untuk selfie |
| 🌅 **Orientasi** | Landscape (mendatar) atau Portrait (tegak) |
| 🖼 **Kualitas Foto** | High (720p), Medium (480p), Low (240p) |
| 🖼️ **Side Gallery** | Hasil foto langsung muncul di panel kanan |
| 🖼️ **Full Gallery** | Lihat semua foto dalam grid 3 kolom |
| 🗑️ **Tempat Sampah** | Hapus sementara, bisa dikembalikan atau dikosongkan |
| ☁️ **Google Drive Upload** | Upload manual atau otomatis ke folder Google Drive |
| ⚙️ **Settings Drawer** | Panel pengaturan yang bisa digeser dari samping |
| 🔔 **Toast Notifikasi** | Notifikasi pop-up sukses/gagal |

---

## 📁 Struktur Folder

Berikut struktur folder aktual proyek ini:

```text
photo-book/
│
├── assets/
│   ├── frames/            # File PNG bingkai (dibuat otomatis)
│   │   ├── klasik.png
│   │   ├── vintage.png
│   │   ├── neon.png
│   │   ├── film.png
│   │   └── emas.png
│   ├── image/             # Hasil foto disimpan di sini
│   └── trash/             # Foto yang dihapus dipindahkan ke sini
│
├── config/
│   ├── credentials.json   # (Anda) download dari Google Cloud Console
│   └── token.json         # (Otomatis) dibuat setelah login OAuth pertama
│
├── modules/
│   ├── __init__.py
│   ├── camera.py          # Mengelola webcam via OpenCV
│   ├── drive_uploader.py  # Autentikasi & upload ke Google Drive
│   ├── frame_handler.py   # Generate & aplikasikan bingkai
│   └── ui.py              # Seluruh antarmuka CustomTkinter
│
├── main.py                # Entry point aplikasi
├── requirements.txt       # Dependensi Python
└── README.md              # Dokumentasi ini
```

---

## 🛠️ Prasyarat

- **Python** versi **3.8** atau lebih baru
- **pip** (Python package manager)
- **Webcam** terhubung ke komputer
- Koneksi internet (hanya jika ingin upload ke Google Drive)

---

## 🚀 Instalasi & Menjalankan

### 1. Clone atau download repositori ini

```bash
git clone https://github.com/username/photo-book.git
cd photo-book
```

### 2. (Opsional) Buat virtual environment

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Jalankan aplikasi

```bash
python main.py
```

Aplikasi akan terbuka dan kamera langsung aktif (live preview).

---

## 🔐 Setup Google Drive (Opsional)

Fitur upload ke Google Drive **tidak wajib**. Aplikasi tetap bisa digunakan untuk mengambil foto tanpa konfigurasi ini.

> **Catatan:** File `config/credentials.json` sudah disertakan sebagai contoh. Jika ingin menggunakan akun Google sendiri, ikuti langkah berikut:

1. Buka [Google Cloud Console](https://console.cloud.google.com/)
2. Buat **project baru** (atau pilih project yang sudah ada)
3. Buka menu ☰ → **APIs & Services** → **Library**
4. Cari **"Google Drive API"** → klik **Enable**
5. Buka menu ☰ → **APIs & Services** → **Credentials**
6. Klik **Create Credentials** → **OAuth 2.0 Client IDs**
   - **Application type:** Desktop app
   - **Name:** Photobooth App (atau terserah)
7. Klik **Create**, lalu **Download JSON**
8. Rename file yang diunduh menjadi **`credentials.json`**
9. Letakkan di folder **`config/`**, timpa file yang sudah ada

**Selesai!** Saat pertama kali mengklik tombol "Connect" di aplikasi, browser akan terbuka untuk login Google. Token akan tersimpan otomatis di `config/token.json`.

---

## 📖 Alur Penggunaan (Flow)

Berikut panduan langkah demi langkah menggunakan aplikasi:

### 🟢 1. Buka Aplikasi
Jalankan `python main.py`. Kamera akan otomatis aktif dan menampilkan **live preview** di panel kiri. Panel kanan menampilkan galeri hasil foto.

### ⚙️ 2. Atur Pengaturan (Opsional)
Klik tombol **⚙️ Pengaturan** di pojok kanan atas untuk membuka panel pengaturan:

| Pengaturan | Opsi |
|-----------|------|
| 🌅 **Orientasi** | Landscape / Portrait |
| ⏱ **Timer** | 0s (instan) / 3 Detik / 5 Detik / 10 Detik |
| 📸 **Burst** | 1 / 3 / 5 / 10 foto per jepretan |
| 💡 **Flash** | On / Off |
| 🔲 **Grid** | On / Off |
| 🔄 **Mirror** | On / Off (selfie mode) |
| 🖼️ **Kualitas** | High (720p) / Medium (480p) / Low (240p) |

### 🖼️ 3. Pilih Bingkai (Opsional)
Masih di panel pengaturan, pilih bingkai yang diinginkan:
- ❌ **Tanpa Bingkai**
- ⬛ **Klasik** — Border hitam tebal dengan sudut putih
- 🟫 **Vintage** — Border cokelat dengan ornament
- 💜 **Neon** — Border glow warna-warni
- 🎞️ **Film** — Gaya film strip dengan lubang sproket
- 👑 **Emas** — Border emas mewah dengan aksen sudut

Bingkai akan langsung terlihat di **live preview** secara real-time.

### 📸 4. Ambil Foto
Klik tombol besar **📸 AMBIL FOTO** di bawah viewfinder.
- Jika timer diatur > 0s, akan muncul hitungan mundur di tombol.
- Jika flash aktif, layar akan berkedip putih sesaat.
- Jika burst > 1, foto akan diambil beruntun.
- Foto tersimpan otomatis ke folder `assets/image/`.

### 🖼️ 5. Lihat & Kelola Foto
- **Side Gallery:** Foto yang baru diambil langsung muncul di panel kanan (tab Kamera).
- **Full Gallery:** Klik tab **🖼️ Galeri** untuk melihat semua foto dalam grid 3 kolom.
- **Hapus:** Klik tombol **🗑️ Hapus Semua** untuk memindahkan foto ke tempat sampah.
- **Restore:** Buka tab **🗑️ Sampah** → klik **♻️ Kembalikan Semua** atau pilih foto satu per satu.

### ☁️ 6. Upload ke Google Drive

**Cara 1 — Auto Upload:**
1. Klik **Connect** di footer panel kanan → login Google di browser.
2. Pastikan toggle **Auto Upload** dalam posisi ON (hijau).
3. Setiap foto yang diambil akan otomatis diupload ke folder **"Photobooth Captures"** di Google Drive.

**Cara 2 — Upload Manual:**
1. Centang foto yang ingin diupload (di side gallery atau full gallery).
2. Klik tombol **☁️ Upload** atau **☁️ Upload Terpilih**.
3. Foto akan diupload ke folder Google Drive yang sama.

> **Folder tujuan:** Aplikasi akan mencari folder bernama **"Photobooth Captures"** di Google Drive. Jika belum ada, folder tersebut akan dibuat otomatis.

---

## 🧠 Penjelasan Modul

| Modul | Fungsi |
|-------|--------|
| **`main.py`** | Entry point. Inisialisasi window CustomTkinter, menghubungkan semua komponen, dan menjalankan event loop. |
| **`modules/camera.py`** | Membungkus OpenCV `VideoCapture`. Fungsi: start/stop kamera, get frame, set resolusi, capture foto tunggal & burst. |
| **`modules/frame_handler.py`** | Generate bingkai PNG (jika belum ada) dan overlay bingkai ke foto menggunakan alpha compositing PIL. |
| **`modules/drive_uploader.py`** | OAuth2 authentication via `google-auth-oauthlib`, mencari/membuat folder di Google Drive, upload file. |
| **`modules/ui.py`** | Seluruh UI: toolbar, viewfinder, gallery, trash, settings drawer, event handlers, notifikasi. |
| **`config/credentials.json`** | Client ID & secret OAuth 2.0 dari Google Cloud Console. |
| **`config/token.json`** | Token refresh OAuth (dibuat otomatis setelah login pertama). |

---

## 📝 Catatan Penting

- **credentials.json** sudah disertakan sebagai contoh (client ID test). Untuk production, ganti dengan credentials dari akun Google Anda sendiri.
- **token.json** akan dibuat otomatis setelah login OAuth pertama. Jangan di-commit ke repo publik (sudah masuk `.gitignore` jika ada).
- Frame PNG di `assets/frames/` dibuat otomatis saat pertama kali aplikasi dijalankan — tidak perlu disertakan di repo.
- Aplikasi membutuhkan **webcam** yang terhubung. Jika tidak ada webcam, akan muncul pesan error di viewfinder.
- Foto disimpan di `assets/image/` dan file lampau bisa dihapus secara berkala jika sudah terupload ke Drive.
- Untuk menghentikan aplikasi, tutup jendela atau tekan `Ctrl+C` di terminal.

---

## 🐍 Lisensi

Proyek ini bersifat open-source. Silakan digunakan, dimodifikasi, dan disebarluaskan sesuai kebutuhan.