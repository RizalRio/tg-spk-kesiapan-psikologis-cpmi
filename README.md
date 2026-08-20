# Sistem Pendukung Keputusan (SPK) Kesiapan Psikologis CPMI

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.0-092E20?style=flat&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4.x-38B2AC?style=flat&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![NumPy](https://img.shields.io/badge/NumPy-2.x-013243?style=flat&logo=numpy&logoColor=white)](https://numpy.org/)
[![Pandas](https://img.shields.io/badge/Pandas-3.x-150458?style=flat&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)

Aplikasi web Sistem Pendukung Keputusan (SPK) berbasis metode hybrid **Analytic Hierarchy Process (AHP)** dan **Technique for Order of Preference by Similarity to Ideal Solution (TOPSIS)** untuk mengukur dan merekomendasikan **Kesiapan Psikologis Calon Pekerja Migran Indonesia (CPMI)** sebelum ditempatkan di luar negeri.

---

## 📌 Fitur Utama

Sistem ini mendukung *Role-Based Access Control* (RBAC) yang memisahkan hak akses antara **Pakar (Psikolog/HRD)** dan **Admin (P3MI)**:

### 1. Panel Pakar (Evaluasi AHP)
- **Input Perbandingan Berpasangan (Pairwise Comparison)**: Penilaian 28 kombinasi pasangan kriteria (C1-C8) menggunakan Skala Saaty (1-9).
- **Kalkulasi Bobot Prioritas & Uji Konsistensi ($CR$)**: Otomatisasi perhitungan *Priority Vector*, Eigen Value ($\lambda_{\max}$), *Consistency Index* ($CI$), dan *Consistency Ratio* ($CR \le 0.1$).

### 2. Panel Admin / P3MI (Komputasi TOPSIS & Manajemen)
- **Manajemen & Import Batch Data CPMI**: Upload data kandidat dan skor kriteria (C1-C8) via file Excel (`.xlsx`) atau CSV.
- **Agregasi Bobot Multi-Pakar**: Penggabungan bobot prioritas kriteria dari beberapa pakar yang hasil penilaiannya teruji konsisten ($CR \le 0.1$).
- **Eksekusi Perankingan TOPSIS**: Komputasi normalisasi Euclidean, pembobotan matriks, penentuan Solusi Ideal Positif ($A^+$) dan Negatif ($A^-$), perhitungan Jarak Euclidean ($D^+, D^-$), serta Nilai Preferensi ($CC_i$).
- **Kategorisasi Kesiapan Psikologis**:
  - **Siap** ($CC_i \ge 0.60$)
  - **Cukup Siap** ($0.40 \le CC_i < 0.60$)
  - **Perlu Pelatihan Khusus** ($CC_i < 0.40$)
- **Rekomendasi Program Intervensi Psikologis**: Deteksi otomatis kriteria-kriteria dengan skor lemah ($< 3.5$) bagi kandidat yang belum *Siap*, lengkap dengan rekomendasi program intervensi spesifik (misal: Konseling Motivasi, Terapi Regulasi Emosi, Pelatihan Lintas Budaya).
- **Cetak & Export Laporan CSV**: Unduh hasil akhir perankingan dan status kelayakan kandidat secara langsung.

---

## 🛠️ Teknologi & Dependensi

- **Language**: Python 3.11+
- **Web Framework**: Django 6.0.4
- **Database Engine**: PostgreSQL / SQLite
- **Mathematics & Data Engineering**: NumPy 2.4.4, Pandas 3.0.2, OpenPyXL 3.1.5
- **Frontend & Styling**: Tailwind CSS 4.4.2 (`django-tailwind`), DaisyUI, HTML5, Vanilla JavaScript

---

## 🚀 Panduan Instalasi & Jalankan Lokal

### 1. Prasyarat
- Python 3.11 atau versi lebih baru.
- Node.js & NPM (diperlukan untuk kompilasi Tailwind CSS).
- PostgreSQL (opsional jika ingin menggunakan database relational PostgreSQL).

### 2. Clone Repository & Setup Virtual Environment
```bash
# Clone repository
git clone https://github.com/username/tg-skripsi-cpmi.git
cd tg-skripsi-cpmi

# Buat virtual environment
python -m venv venv

# Aktivasi virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate
```

### 3. Instalasi Dependensi Python
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Database & Migrasi
Buka file `spk_skripsi/settings.py` dan sesuaikan kredensial database PostgreSQL Anda pada bagian `DATABASES`.

Jalankan migrasi database:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Buat Superuser & Seed Data Uji Coba

#### A. Opsi Manual (Superuser)
```bash
python manage.py createsuperuser
```

#### B. Opsi Otomatis (Default Seeder Command)
Untuk langsung mengisi database dengan data uji coba siap pakai (Master Kriteria C1-C8, 3 Akun Pengguna, Penilaian AHP Pakar yang konsisten, dan 5 Kandidat CPMI beserta skornya):
```bash
python manage.py seed_data
```

**Kredensial Akun Bawaan Seeder:**
| Role | Username | Password | Nama / Deskripsi |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `adminpassword` | Administrator P3MI (Superuser & Staff) |
| **Pakar 1** | `pakar1` | `pakarpassword` | Dr. Anita Rahma, M.Psi., Psikolog ($CR \le 0.1$) |
| **Pakar 2** | `pakar2` | `pakarpassword` | Budi Perkasa, S.Psi., HRD ($CR \le 0.1$) |

### 6. Build & Setup Tailwind CSS
```bash
python manage.py tailwind install
python manage.py tailwind build
```

### 7. Jalankan Server Pengembang
```bash
python manage.py runserver
```
Buka browser Anda di `http://127.0.0.1:8000/`.

---

## 📁 Berkas Data Dummy Pengujian (Sample Import Files)

Telah disediakan 2 berkas data dummy siap pakai di root proyek untuk menguji fitur **Import Data CPMI**:
1. **[`sample_data_cpmi.csv`](file:///d:/projects/tg-skripsi-cpmi/sample_data_cpmi.csv)**: Berkas CSV berisi 15 kandidat CPMI (`PMI-006` s.d. `PMI-020`) beserta skor 8 kriteria psikologis (C1-C8).
2. **[`sample_data_cpmi.xlsx`](file:///d:/projects/tg-skripsi-cpmi/sample_data_cpmi.xlsx)**: Berkas Excel berisi data yang sama untuk pengujian import `.xlsx`.

### Struktur Kolom Sesuai Ketentuan Import:
| Kode PMI | Nama | Jenis Kelamin | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| PMI-006 | Siti Rahmawati | P | 4.8 | 4.5 | 4.9 | 4.7 | 4.6 | 4.8 | 4.9 | 4.5 |
| PMI-007 | Budi Prasetyo | L | 4.6 | 4.7 | 4.8 | 4.5 | 4.9 | 4.6 | 4.7 | 4.8 |
| ... | ... | ... | ... | ... | ... | ... | ... | ... | ... | ... |

---

## 📐 Struktur Direktori Project

```text
tg-skripsi-cpmi/
├── core_app/              # Django App Utama (Models, Views, Templates, Admin)
│   ├── migrations/        # Database Migrations
│   ├── templates/         # Django HTML Templates (auth, dashboard)
│   ├── models.py          # Schema ORM (User, Kriteria, PairwiseAHP, CPMI, SkorCPMI, HasilTopsis)
│   ├── views.py           # Controller / View Logic & RBAC Guards
│   └── urls.py            # Routing URL core_app
├── services/              # Engine Komputasi (Service Layer Pattern)
│   ├── ahp_calculator.py  # Algoritma AHP, Consistency Check, Agregasi
│   └── topsis_calculator.py # Algoritma TOPSIS (Euclidean, Solusi Ideal, CCi)
├── spk_skripsi/           # Root Project Settings & Configuration
│   ├── settings.py        # Django Configuration
│   └── urls.py            # Main URL Router
├── theme/                 # Tailwind CSS Theme Application
├── docs/                  # Dokumentasi Lengkap Sistem & Metodologi
│   ├── architecture.md             # Arsitektur & Alur Kerja Sistem
│   ├── ahp_topsis_methodology.md   # Formulasi Matematis AHP & TOPSIS
│   ├── database_schema.md          # Schema & Spesifikasi Database (ERD)
│   ├── user_manual.md              # Panduan Penggunaan Pengguna
│   └── api_views_guide.md          # Katalog Routing & Views API
├── manage.py              # Utility CLI Django
├── requirements.txt       # Daftar Package & Library Python
└── test_topsis.py         # Script Test & Simulasi Komputasi TOPSIS
```

---

## 📚 Dokumentasi Terperinci (`docs/`)

Untuk penjelasan sistem yang lebih rinci, Anda dapat membaca berkas dokumen pada folder [`docs/`](file:///d:/projects/tg-skripsi-cpmi/docs):

1. 🏛️ [Arsitektur & Alur Kerja Sistem](file:///d:/projects/tg-skripsi-cpmi/docs/architecture.md)
2. 🧮 [Formulasi Matematis Metodologi AHP & TOPSIS](file:///d:/projects/tg-skripsi-cpmi/docs/ahp_topsis_methodology.md)
3. 🗄️ [Schema Database & Diagram ERD](file:///d:/projects/tg-skripsi-cpmi/docs/database_schema.md)
4. 📖 [Panduan Pengguna (User Manual)](file:///d:/projects/tg-skripsi-cpmi/docs/user_manual.md)
5. 🔗 [Katalog Routing & Architecture Views](file:///d:/projects/tg-skripsi-cpmi/docs/api_views_guide.md)

---

## 📄 Lisensi & Hak Cipta

Copyright © 2026 - **Universitas Mercu Buana Yogyakarta**  
Dikembangkan untuk keperluan Skripsi / Tugas Akhir Sistem Pendukung Keputusan Kesiapan Psikologis CPMI.
