# Arsitektur & Alur Kerja Sistem (SPK CPMI AHP-TOPSIS)

Dokumen ini menjelaskan arsitektur perangkat lunak, komponen-komponen utama, alur eksekusi data, serta mekanisme *Role-Based Access Control* (RBAC) pada aplikasi **SPK CPMI**.

---

## 1. Pola Arsitektur Perangkat Lunak

Aplikasi dibangun menggunakan pola arsitektur **Model-View-Template (MVT)** dari Django yang dipadukan dengan **Service Layer Pattern** untuk memisahkan logika komputasi matematika kompleks dari controller/views.

```text
┌───────────────────────────────────────────────────────────────────────────┐
│                           PRESENTATION LAYER                              │
│  Django HTML Templates + Tailwind CSS + Micro-Animations                  │
│  (core_app/templates/dashboard/, auth/login.html)                         │
└─────────────────────────────────────┬─────────────────────────────────────┘
                                      │ HTTP Request / Response
                                      ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                            CONTROLLER / VIEW LAYER                        │
│  Django Views (`core_app/views.py`)                                       │
│  - Guard Authentikasi & RBAC (`@login_required`, role check)             │
│  - Form Processing & Validation                                           │
│  - Database Transaction Management (`transaction.atomic`)                 │
└───────────────┬───────────────────────────────────────────┬───────────────┘
                │                                           │
                │ ORM Calls                                 │ Execute Calculations
                ▼                                           ▼
┌───────────────────────────────────────┐   ┌───────────────────────────────┐
│            DATA LAYER                 │   │         SERVICE LAYER         │
│  Django ORM Models (`models.py`)      │   │  Mathematical Engines         │
│  - User, Kriteria, PairwiseAHP        │   │  - AHPCalculator              │
│  - CPMI, SkorCPMI, HasilTopsis        │   │  - TOPSISCalculator           │
└───────────────────┬───────────────────┘   └───────────────────────────────┘
                    │
                    ▼
┌───────────────────────────────────────┐
│            DATABASE LAYER             │
│  PostgreSQL / SQLite Database         │
└───────────────────────────────────────┘
```

---

## 2. Pemisahan Komponen Utama

### A. Presentation Layer (UI/UX)
- Menggunakan **Tailwind CSS** via `django-tailwind` (`theme` app) dan DaisyUI components.
- Mengadopsi **Responsive Drawer Layout** ([base.html](file:///d:/projects/tg-skripsi-cpmi/core_app/templates/base.html)) yang menyesuaikan menu navigasi secara dinamis berdasarkan role pengakses.
- Dilengkapi dengan *toast notification system* untuk memberikan umpan balik aksi user (sukses, error, warning).

### B. Controller & Router Layer
- Berada di [core_app/views.py](file:///d:/projects/tg-skripsi-cpmi/core_app/views.py) dan [core_app/urls.py](file:///d:/projects/tg-skripsi-cpmi/core_app/urls.py).
- Bertanggung jawab menerima request pengguna, memeriksa autentikasi dan peran (RBAC), memanggil ORM atau Service Layer, lalu mengembalikan template HTTP response.

### C. Service Layer (Algorithmic Engine)
- Berada di folder [services/](file:///d:/projects/tg-skripsi-cpmi/services).
- **`AHPCalculator`** ([ahp_calculator.py](file:///d:/projects/tg-skripsi-cpmi/services/ahp_calculator.py)): Menerima input matriks $n \times n$, mengkalkulasi bobot prioritas kriteria, nilai eigen, $CI$, dan $CR$. Juga menyediakan fungsi agregasi `agregasi_bobot_pakar()`.
- **`TOPSISCalculator`** ([topsis_calculator.py](file:///d:/projects/tg-skripsi-cpmi/services/topsis_calculator.py)): Menerima matriks keputusan $m \times n$ dan bobot kriteria, menghitung normalisasi Euclidean, matriks terbobot, solusi ideal positif/negatif, jarak Euclidean $D^+/D^-$, dan nilai kedekatan relatif $CC_i$.

### D. Data Layer (Persistence)
- Menggunakan Django ORM dengan PostgreSQL/SQLite.
- Semua manipulasi data yang melibatkan *bulk insert* atau *bulk update* dilindungi oleh transaksi atomik database (`with transaction.atomic()`).

---

## 3. Role-Based Access Control (RBAC)

Aplikasi memiliki dua peran (Role) utama yang didefinisikan pada model `User`:

```mermaid
graph TD
    User([Pengguna Login]) --> CheckRole{Role Pengguna?}
    CheckRole -->|Admin / P3MI| AdminNav[Access Admin Views]
    CheckRole -->|Pakar / HRD| PakarNav[Access Pakar Views]

    subgraph Akses Admin
        AdminNav --> A1[Dashboard Summary]
        AdminNav --> A2[Import Data CPMI & Skor]
        AdminNav --> A3[Agregasi Bobot Pakar AHP]
        AdminNav --> A4[Eksekusi Komputasi TOPSIS]
        AdminNav --> A5[Hasil Perankingan & Export CSV]
        AdminNav --> A6[Rekomendasi Intervensi Psikologis]
    end

    subgraph Akses Pakar
        PakarNav --> P1[Dashboard Evaluasi Pakar]
        PakarNav --> P2[Input Matriks Pairwise AHP 28 Pasang]
    end
```

---

## 4. Alur Kerja Komputasi Data (Data Flow Lifecycle)

### Fasa 1: Pembobotan Kriteria AHP (Panel Pakar & Admin)
1. Pakar login dan membuka menu **Penilaian AHP**.
2. Pakar menginput 28 kombinasi perbandingan berpasangan (Skala Saaty 1-9) antar kriteria (C1-C8).
3. System menyimpan nilai $a_{ij}$, nilai diagonal $a_{ii}=1.0$, dan nilai kebalikan/resiprokal $a_{ji} = 1/a_{ij}$ ke dalam tabel `PairwiseAHP`.
4. Pakar dapat melihat status konsistensi penilaiatnya ($CR \le 0.1$).
5. Admin membuka menu **Agregasi Bobot Pakar**. Sistem memfilter pakar dengan penilaian konsisten, lalu menghitung rata-rata bobot kriteria dan menyimpannya ke kolom `bobot_agregasi` pada tabel `Kriteria`.

### Fasa 2: Perankingan Candidate TOPSIS & Intervensi (Panel Admin)
1. Admin mengimpor berkas Excel/CSV berisi daftar kandidat CPMI beserta 8 nilai kriteria (skor 1-5).
2. Data disimpan ke tabel `CPMI` dan `SkorCPMI`.
3. Admin menekan tombol **Eksekusi TOPSIS**.
4. Controller mengambil `bobot_agregasi` kriteria dan matriks keputusan dari `SkorCPMI`, lalu mengirimnya ke `TOPSISCalculator`.
5. Engine TOPSIS menghitung nilai $D^+$, $D^-$, dan preferensi $CC_i$.
6. Controller mengurutkan kandidat secara *descending* berdasarkan $CC_i$, menentukan status kesiapan (Siap / Cukup Siap / Perlu Pelatihan Khusus), lalu menyimpannya ke tabel `HasilTopsis`.
7. Admin dapat mengunduh Laporan CSV atau melihat **Rekomendasi Intervensi Psikologis** untuk kandidat yang memiliki skor kriteria di bawah ambang batas ($< 3.5$).
