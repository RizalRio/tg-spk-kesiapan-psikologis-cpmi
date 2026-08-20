# Katalog Routing URL & Arsitektur Views API

Dokumen ini mendokumentasikan katalog URL route, view handler, proteksi keamanan, serta mapping template HTML pada aplikasi **SPK CPMI**.

---

## 1. Ringkasan Routing URL (URL Routing Table)

Seluruh route didefinisikan pada file [core_app/urls.py](file:///d:/projects/tg-skripsi-cpmi/core_app/urls.py):

| Pattern URL | Nama Route (`name`) | View Handler Function | Pengakses Berizin | Method |
| :--- | :--- | :--- | :--- | :---: |
| `/` | `login` | `login_view` | Publik / Guest | GET, POST |
| `/logout/` | `logout` | `logout_view` | Authenticated | GET, POST |
| `/admin-dashboard/` | `dashboard_admin` | `dashboard_admin` | Admin | GET |
| `/pakar-dashboard/` | `dashboard_pakar` | `dashboard_pakar` | Pakar | GET |
| `/admin-dashboard/import/` | `import_cpmi` | `import_data_cpmi` | Admin | GET, POST |
| `/pakar-dashboard/pairwise/`| `input_pairwise` | `input_pairwise` | Pakar | GET, POST |
| `/admin-dashboard/agregasi/`| `agregasi_ahp` | `agregasi_ahp_view` | Admin | GET, POST |
| `/admin-dashboard/eksekusi-topsis/` | `eksekusi_topsis` | `perangkingan_topsis_view` | Admin | GET, POST |
| `/admin-dashboard/hasil-perangkingan/`| `hasil_topsis` | `hasil_topsis_view` | Admin | GET |
| `/admin-dashboard/cetak-laporan-csv/`| `export_csv` | `export_csv_view` | Admin | GET |
| `/admin-dashboard/rekomendasi-intervensi/`| `rekomendasi_intervensi`| `rekomendasi_intervensi_view` | Admin | GET |
| `/admin-dashboard/analisis-sensitivitas/`| `analisis_sensitivitas` | `analisis_sensitivitas_view` | Admin | GET |

---

## 2. Spesifikasi Detail Views ([core_app/views.py](file:///d:/projects/tg-skripsi-cpmi/core_app/views.py))

### A. Authentication Views

#### `login_view(request)`
- **Tujuan**: Memproses otentikasi login pengguna menggunakan `AuthenticationForm` bawaan Django.
- **Proteksi**: Jika pengguna sudah login, diarahkan otomatis ke dashboard sesuai role via `redirect_based_on_role()`.
- **Template**: `auth/login.html`

#### `logout_view(request)`
- **Tujuan**: Mengakhiri sesi pengguna (`logout()`) dan mengarahkan kembali ke halaman login.

---

### B. Admin Views

#### `dashboard_admin(request)`
- **Proteksi**: `@login_required`, Role Guard `request.user.role == 'Admin'`.
- **Tugas**: Menghitung total kandidat CPMI, total pengguna, mengambil 5 data CPMI terbaru, serta mengagregasi statistik status kesiapan (**Siap**, **Cukup Siap**, **Perlu Pelatihan Khusus**) untuk grafik Chart.js.
- **Template**: `dashboard/admin.html`

#### `import_data_cpmi(request)`
- **Proteksi**: `@login_required`, Role Guard `Admin`.
- **Tugas**: Menerima unggahan berkas Excel (`.xlsx`) atau `.csv` via `request.FILES['file_data']`. Membaca data dengan `pandas`, menggunakan `transaction.atomic()` untuk upsert data `CPMI` dan 8 `SkorCPMI` per kandidat.
- **Template**: `dashboard/import_cpmi.html`

#### `agregasi_ahp_view(request)`
- **Proteksi**: `@login_required`, Role Guard `Admin`.
- **Tugas**: Menarik penilaian seluruh Pakar dari `PairwiseAHP`. Untuk setiap pakar yang teruji konsisten ($CR \le 0.1$), bobotnya dikumpulkan. Jika POST, sistem menghitung rata-rata agregasi bobot (`agregasi_bobot_pakar`) dan memperbarui kolom `bobot_agregasi` pada tabel `Kriteria`.
- **Template**: `dashboard/agregasi_ahp.html`

#### `perangkingan_topsis_view(request)`
- **Proteksi**: `@login_required`, Role Guard `Admin`.
- **Tugas**: Memeriksa kelengkapan `bobot_agregasi` kriteria dan matriks keputusan dari `SkorCPMI`. Jika POST, menginstansiasi `TOPSISCalculator`, mengeksekusi komputasi, mengurutkan $CC_i$ secara *descending*, lalu menyimpan peringkat dan status kesiapan ke tabel `HasilTopsis`.
- **Template**: `dashboard/eksekusi_topsis.html`

#### `hasil_topsis_view(request)`
- **Proteksi**: `@login_required`, Role Guard `Admin`.
- **Tugas**: Menampilkan daftar hasil akhir komputasi TOPSIS dari tabel `HasilTopsis` yang diurutkan berdasarkan peringkat.
- **Template**: `dashboard/hasil_topsis.html`

#### `export_csv_view(request)`
- **Proteksi**: `@login_required`, Role Guard `Admin`.
- **Tugas**: Menggenerate HttpResponse bertipe `text/csv` dengan header `Content-Disposition: attachment; filename="Laporan_Kesiapan_CPMI.csv"`. Menulis header kolom dan seluruh baris data perankingan kandidat.

#### `rekomendasi_intervensi_view(request)`
- **Proteksi**: `@login_required`, Role Guard `Admin`.
- **Tugas**: Memfilter kandidat yang status kesiapannya **BUKAN "Siap"**. Mengevaluasi skor mentah kriteria kandidat ($x_{ij} < 3.5$) dan memetakan rekomendasi modul program intervensi psikologis spesifik (C1-C8).
- **Template**: `dashboard/rekomendasi_intervensi.html`

---

### C. Pakar Views

#### `dashboard_pakar(request)`
- **Proteksi**: `@login_required`, Role Guard `request.user.role == 'Pakar'`.
- **Tugas**: Mengecek apakah Pakar telah mengisi 64 entri ($8 \times 8$) matriks perbandingan berpasangan. Jika lengkap, menjalankan `AHPCalculator` untuk menampilkan nilai $CR$ dan bobot prioritas kriteria pakar tersebut.
- **Template**: `dashboard/pakar.html`

#### `input_pairwise(request)`
- **Proteksi**: `@login_required`, Role Guard `Pakar`.
- **Tugas**: Menghasilkan 28 kombinasi pasangan kriteria. Saat POST, secara atomik menyimpan nilai diagonal ($a_{ii}=1.0$), nilai arah maju ($a_{ij}$), dan nilai arah kebalikan ($a_{ji}=1.0/a_{ij}$) ke tabel `PairwiseAHP`.
- **Template**: `dashboard/input_pairwise.html`
