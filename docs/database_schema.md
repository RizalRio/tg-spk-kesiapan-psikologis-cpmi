# Spesifikasi Schema Database & Diagram ERD

Dokumen ini berisi arsitektur data, diagram hubungan antar entitas (*Entity-Relationship Diagram*), serta spesifikasi struktur tabel database yang digunakan oleh aplikasi **SPK CPMI**.

---

## 1. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    core_app_user ||--o{ core_app_pairwiseahp : "menginput penilaian"
    core_app_kriteria ||--o{ core_app_pairwiseahp : "sebagai kriteria baris/kolom"
    core_app_cpmi ||--o{ core_app_skorcpmi : "memiliki skor"
    core_app_kriteria ||--o{ core_app_skorcpmi : "dinilai pada"
    core_app_cpmi ||--|| core_app_hasiltopsis : "menghasilkan peringkat"

    core_app_user {
        bigint id PK
        varchar username
        varchar password
        varchar role "Admin | Pakar"
        varchar nama_lengkap
    }

    core_app_kriteria {
        bigint id PK
        varchar kode_kriteria UK "C1-C8"
        varchar nama_kriteria
        varchar tipe "Benefit"
        numeric bobot_agregasi
    }

    core_app_pairwiseahp {
        bigint id PK
        bigint id_user_id FK
        bigint kriteria_baris_id FK
        bigint kriteria_kolom_id FK
        double_precision nilai_perbandingan
    }

    core_app_cpmi {
        bigint id PK
        varchar kode_cpmi UK
        varchar nama_lengkap
        varchar jenis_kelamin "L | P"
    }

    core_app_skorcpmi {
        bigint id PK
        bigint id_cpmi_id FK
        bigint id_kriteria_id FK
        numeric nilai "1.00 - 5.00"
    }

    core_app_hasiltopsis {
        bigint id PK
        bigint id_cpmi_id FK, UK
        numeric jarak_positif
        numeric jarak_negatif
        numeric nilai_preferensi
        integer peringkat
        varchar status_kesiapan
    }
```

---

## 2. Spesifikasi Detail Tabel Database

### A. Tabel `core_app_user` (Custom User Model)
Mengolah data akun pengguna aplikasi dan hak akses (RBAC).

| Nama Kolom | Tipe Data | Constraints | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | BigAutoField | Primary Key | ID unik pengguna |
| `username` | VarChar(150) | Unique, Not Null | Username untuk autentikasi login |
| `password` | VarChar(128) | Not Null | Hashed password Django |
| `role` | VarChar(10) | Not Null | Peran pengguna: `'Admin'` atau `'Pakar'` |
| `nama_lengkap`| VarChar(150) | Not Null | Nama lengkap pengguna |
| `is_staff` | Boolean | Not Null | Akses Django Admin Panel |
| `is_superuser`| Boolean | Not Null | Status superuser |

### B. Tabel `core_app_kriteria`
Menyimpan data master 8 kriteria psikologis beserta bobot agregasi AHP.

| Nama Kolom | Tipe Data | Constraints | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | BigAutoField | Primary Key | ID unik kriteria |
| `kode_kriteria`| VarChar(10) | Unique, Not Null | Kode kriteria (contoh: `'C1'`, `'C2'`, ..., `'C8'`) |
| `nama_kriteria`| VarChar(100) | Not Null | Nama kriteria psikologis |
| `tipe` | VarChar(10) | Default: `'Benefit'` | Tipe kriteria (`Benefit`) |
| `bobot_agregasi`| Decimal(5,4)| Nullable | Nilai bobot prioritas akhir hasil agregasi AHP |

### C. Tabel `core_app_pairwiseahp`
Menyimpan matriks perbandingan berpasangan (Skala Saaty) yang dimasukkan oleh pengguna ber-role Pakar.

| Nama Kolom | Tipe Data | Constraints | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | BigAutoField | Primary Key | ID unik entri pairwise |
| `id_user_id` | BigInt | Foreign Key (`core_app_user`) | FK ke User Pakar yang menginput |
| `kriteria_baris_id`| BigInt | Foreign Key (`core_app_kriteria`) | FK Kriteria posisi baris ($i$) |
| `kriteria_kolom_id`| BigInt | Foreign Key (`core_app_kriteria`) | FK Kriteria posisi kolom ($j$) |
| `nilai_perbandingan`| Double Precision | Not Null | Nilai perbandingan $a_{ij}$ (1.0 - 9.0 atau resiprokal) |

*Constraint Tambahan*: `unique_together = ('id_user', 'kriteria_baris', 'kriteria_kolom')` untuk mencegah duplikasi pasangan per pakar.

### D. Tabel `core_app_cpmi`
Menyimpan identitas entitas alternatif kandidat CPMI.

| Nama Kolom | Tipe Data | Constraints | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | BigAutoField | Primary Key | ID unik kandidat |
| `kode_cpmi` | VarChar(20) | Unique, Not Null | Nomor Induk / Kode CPMI |
| `nama_lengkap`| VarChar(150) | Not Null | Nama lengkap kandidat |
| `jenis_kelamin`| VarChar(20) | Not Null | Jenis kelamin (`'L'` atau `'P'`) |

### E. Tabel `core_app_skorcpmi`
Menyimpan matriks keputusan awal (skor mentah 8 kriteria per kandidat).

| Nama Kolom | Tipe Data | Constraints | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | BigAutoField | Primary Key | ID unik skor |
| `id_cpmi_id` | BigInt | Foreign Key (`core_app_cpmi`) | FK Kandidat CPMI |
| `id_kriteria_id`| BigInt | Foreign Key (`core_app_kriteria`) | FK Kriteria |
| `nilai` | Decimal(4,2)| Min: 0.00, Max: 5.00 | Nilai skor kriteria ($x_{ij}$) |

*Constraint Tambahan*: `unique_together = ('id_cpmi', 'id_kriteria')`

### F. Tabel `core_app_hasiltopsis`
Menyimpan output komputasi perankingan TOPSIS dan status kelayakan kesiapan.

| Nama Kolom | Tipe Data | Constraints | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | BigAutoField | Primary Key | ID unik hasil |
| `id_cpmi_id` | BigInt | OneToOne (`core_app_cpmi`) | Relasi 1-to-1 ke CPMI |
| `jarak_positif`| Decimal(10,4)| Not Null | Nilai Jarak Euclidean Solusi Positif ($D^+$) |
| `jarak_negatif`| Decimal(10,4)| Not Null | Nilai Jarak Euclidean Solusi Negatif ($D^-$) |
| `nilai_preferensi`| Decimal(10,4)| Not Null | Nilai kedekatan relatif ($CC_i$) |
| `peringkat` | PositiveInteger| Not Null | Peringkat kandidat (1, 2, 3, dst.) |
| `status_kesiapan`| VarChar(50) | Not Null | Status: `'Siap'`, `'Cukup Siap'`, `'Perlu Pelatihan Khusus'` |
