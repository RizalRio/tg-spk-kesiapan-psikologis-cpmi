# Panduan Pengguna (User Manual) SPK CPMI

Dokumen ini berisi petunjuk langkah demi langkah bagi pengguna dengan peran **Pakar (Psikolog/HRD)** dan **Admin (P3MI)** dalam mengoperasikan aplikasi Sistem Pendukung Keputusan Kesiapan Psikologis CPMI.

---

## 1. Alur Akses & Autentikasi Pengguna

1. Buka browser web dan akses alamat URL aplikasi (misal: `http://localhost:8000/`).
2. Masukkan **Username** dan **Password** pada form Login.
3. Klik tombol **Login Sistem**.
4. Sistem akan secara otomatis mengarahkan halaman sesuai peran pengguna (*Role-Based Redirection*):
   - Jika berperan sebagai **Admin**, pengguna akan diarahkan ke Dashboard Admin (`/admin-dashboard/`).
   - Jika berperan sebagai **Pakar**, pengguna akan diarahkan ke Dashboard Pakar (`/pakar-dashboard/`).

> 💡 **Kredensial Pengujian (Seeder Default `python manage.py seed_data`)**:
> - **Admin**: Username: `admin` | Password: `adminpassword`
> - **Pakar 1**: Username: `pakar1` | Password: `pakarpassword`
> - **Pakar 2**: Username: `pakar2` | Password: `pakarpassword`

---

## 2. Panduan Penggunaan untuk Pakar (Psikolog / HRD)

### A. Dashboard Evaluasi Pakar
- Menampilkan ringkasan status pengisian matriks perbandingan berpasangan (AHP).
- Menampilkan indikator apakah matriks sudah terisi lengkap (28 pasangan) dan apakah hasil penilaian teruji konsisten ($CR \le 0.1$).

### B. Pengisian Penilaian Matriks AHP (Skala Saaty)
1. Pilih menu **Penilaian AHP** pada sidebar kiri.
2. Pengguna akan disajikan 28 baris pasangan perbandingan kriteria (C1 s.d. C8).
3. Untuk setiap pasang kriteria (misalnya *Motivasi Kerja (C1)* vs *Adaptasi Lintas Budaya (C2)*):
   - Pilih nilai kecenderungan kepentingan berdasarkan Skala Saaty (1-9) melalui dropdown menu.
   - Pilih nilai desimal murni yang sesuai (contoh: `1` untuk sama penting, `3` untuk sedikit lebih penting, `0.3333` untuk 1/3, dst.).
4. Setelah selesai mengisi seluruh 28 pasang perbandingan, klik **Simpan Penilaian AHP**.
5. Sistem akan menghitung Consistency Ratio ($CR$). Pengguna dapat melihat hasil bobot prioritas kriteria dan status konsistensi pada dashboard.

---

## 3. Panduan Penggunaan untuk Admin (P3MI)

### A. Dashboard Ringkasan Admin
- Menampilkan metrik total kandidat CPMI, total pengguna registered, serta grafik distribusi status kesiapan kandidat (**Siap**, **Cukup Siap**, **Perlu Pelatihan Khusus**).

### B. Manajemen & Import Data CPMI
1. Pilih menu **Manajemen Data CPMI** pada sidebar.
2. Klik tombol **Pilih Berkas** untuk mengunggah file data kandidat (`.xlsx` atau `.csv`).
3. Pastikan format struktur tabel berkas Excel/CSV memenuhi spesifikasi berikut:

#### Format Spesifikasi Berkas Import Excel/CSV:
| Kode PMI | Nama | Jenis Kelamin | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| CPMI-001 | Budi Santoso | Laki-laki | 4.50 | 4.20 | 4.80 | 4.00 | 3.50 | 4.10 | 4.60 | 4.30 |
| CPMI-002 | Siti Aminah | Perempuan | 3.20 | 3.10 | 3.00 | 2.80 | 3.40 | 3.00 | 3.10 | 2.90 |

> 💡 **Berkas Contoh Data Dummy Pengujian**:
> Untuk menguji proses import, gunakan berkas siap pakai **[`sample_data_cpmi.csv`](file:///d:/projects/tg-skripsi-cpmi/sample_data_cpmi.csv)** atau **[`sample_data_cpmi.xlsx`](file:///d:/projects/tg-skripsi-cpmi/sample_data_cpmi.xlsx)** yang berada di root direktori proyek (berisi 15 kandidat CPMI `PMI-006` s.d. `PMI-020` dengan variasi skor kriteria).

4. Klik **Proses Import Data**. Sistem akan secara otomatis meng-update data CPMI beserta 8 nilai kriteria masing-masing kandidat.

### C. Agregasi Bobot Pakar AHP
1. Pilih menu **Agregasi Bobot Pakar** pada sidebar.
2. Sistem akan menampilkan daftar seluruh pakar beserta status konsistensi penilaian masing-masing ($CR$).
3. Jika terdapat minimal 1 pakar dengan status **Konsisten**, tombol **Hitung Agregasi Bobot** akan aktif.
4. Klik **Hitung Agregasi Bobot**. Sistem akan menghitung rata-rata bobot kriteria dari seluruh pakar yang konsisten dan menyimpannya ke database master Kriteria.

### D. Eksekusi Perankingan TOPSIS
1. Pilih menu **Proses Pemilihan** pada sidebar.
2. Sistem akan menampilkan jumlah kandidat CPMI dan jumlah kriteria yang siap diproses.
3. Klik tombol **Eksekusi TOPSIS**.
4. Engine TOPSIS akan memproses normalisasi matriks, solusi ideal positif/negatif, jarak Euclidean, dan nilai preferensi ($CC_i$).
5. Sistem akan secara otomatis mengarahkan ke halaman **Hasil & Cetak Laporan**.

### E. Melihat Hasil & Export Laporan CSV
1. Pilih menu **Hasil & Cetak Laporan**.
2. Pengguna dapat melihat tabel peringkat akhir kandidat lengkap dengan Kode PMI, Nama, Jarak $D^+$, Jarak $D^-$, Nilai $CC_i$, dan Status Kelayakan.
3. Klik tombol **Export Laporan CSV** di bagian atas tabel untuk mengunduh laporan berkas `.csv`.

### F. Rekomendasi Program Intervensi Psikologis
1. Pilih menu **Rekomendasi Intervensi** pada sidebar.
2. Halaman ini secara khusus menampilkan kandidat yang **TIDAK BERSTATUS "Siap"** (yaitu *Cukup Siap* atau *Perlu Pelatihan Khusus*).
3. Untuk setiap kandidat, sistem menampilkan kriteria-kriteria psikologis yang memiliki skor rendah ($< 3.5$) beserta modul program intervensi spesifik yang disarankan untuk ditindaklanjuti sebelum penempatan.
