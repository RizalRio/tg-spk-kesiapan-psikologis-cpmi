# Formulasi Matematis Metodologi AHP & TOPSIS

Dokumen ini menyajikan penjelas matematis dan langkah-langkah komputasi algoritma **Analytic Hierarchy Process (AHP)** dan **Technique for Order of Preference by Similarity to Ideal Solution (TOPSIS)** yang diimplementasikan pada aplikasi SPK CPMI.

---

## 1. Analytic Hierarchy Process (AHP)

Metode AHP digunakan untuk menentukan bobot kepentingan relatif dari 8 kriteria psikologis ($C_1, C_2, \dots, C_8$).

### A. Skala Perbandingan Berpasangan Saaty
Pakar memberikan penilaian komparatif antar dua kriteria menggunakan Skala Saaty (1–9):

| Nilai Intensitas | Definisi Komparatif |
| :---: | :--- |
| **1** | Kedua kriteria sama pentingnya (*Equal importance*) |
| **3** | Kriteria satu sedikit lebih penting dari kriteria lainnya (*Moderate importance*) |
| **5** | Kriteria satu esensial/jelas lebih penting (*Strong importance*) |
| **7** | Kriteria satu sangat jelas/mutlak lebih penting (*Very strong importance*) |
| **9** | Kriteria satu mutlak jauh lebih penting (*Extreme importance*) |
| **2, 4, 6, 8** | Nilai-nilai antara dua pertimbangan yang berdekatan |
| **Kebalikan (1/x)** | Jika kriteria $i$ memiliki skala $x$ dibanding kriteria $j$, maka kriteria $j$ memiliki nilai $1/x$ dibanding $i$ |

### B. Matriks Perbandingan Berpasangan (Pairwise Matrix)
Berdasarkan $n=8$ kriteria, dibentuk matriks $A_{n \times n}$:
$$A = \begin{bmatrix} 
a_{11} & a_{12} & \dots & a_{1n} \\
a_{21} & a_{22} & \dots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{n1} & a_{n2} & \dots & a_{nn}
\end{bmatrix}$$
dengan sifat $a_{ii} = 1$ dan $a_{ji} = \frac{1}{a_{ij}}$.

Jumlah kombinasi perbandingan berpasangan yang diisi oleh pakar adalah:
$$\frac{n(n-1)}{2} = \frac{8(8-1)}{2} = 28 \text{ pasang}$$

### C. Normalisasi & Vektor Bobot Prioritas ($W_i$)
1. Hitung jumlah kolom:
   $$S_j = \sum_{i=1}^n a_{ij}$$
2. Bagi setiap elemen matriks dengan jumlah kolomnya (Normalisasi):
   $$r_{ij} = \frac{a_{ij}}{S_j}$$
3. Hitung rata-rata baris untuk memperoleh Vektor Bobot Prioritas ($W_i$):
   $$W_i = \frac{1}{n} \sum_{j=1}^n r_{ij}$$

### D. Pengujian Konsistensi (Consistency Ratio / $CR$)
1. Hitung *Weighted Sum Vector* ($WSV$):
   $$WSV_i = \sum_{j=1}^n (a_{ij} \times W_j)$$
2. Hitung *Consistency Vector* ($CV$):
   $$CV_i = \frac{WSV_i}{W_i}$$
3. Hitung Nilai Eigen Maksimum ($\lambda_{\max}$):
   $$\lambda_{\max} = \frac{1}{n} \sum_{i=1}^n CV_i$$
4. Hitung *Consistency Index* ($CI$):
   $$CI = \frac{\lambda_{\max} - n}{n - 1}$$
5. Hitung *Consistency Ratio* ($CR$):
   $$CR = \frac{CI}{RI}$$
   dimana $RI$ adalah *Random Index* standar Saaty berdasarkan ordo matriks $n$:

   | Ordo ($n$) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
   | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
   | **RI** | 0.00 | 0.00 | 0.58 | 0.90 | 1.12 | 1.24 | 1.32 | **1.41** | 1.45 | 1.49 |

6. **Kriteria Kelayakan Konsistensi**:
   $$\text{Jika } CR \le 0.1 \implies \text{Penilaian Pakar KONSISTEN (Valid)}$$
   $$\text{Jika } CR > 0.1 \implies \text{Penilaian Pakar TIDAK KONSISTEN (Harus Diulang)}$$

### E. Agregasi Bobot Multi-Pakar
Bobot akhir kriteria disintesis dari seluruh pakar yang penilaiannya konsisten:
$$W_j^{\text{agregasi}} = \frac{1}{K} \sum_{k=1}^K W_{j,k}$$
dimana $K$ adalah jumlah pakar yang teruji konsisten.

---

## 2. Technique for Order of Preference by Similarity to Ideal Solution (TOPSIS)

Metode TOPSIS digunakan untuk meranking $m$ kandidat CPMI berdasarkan matriks keputusan skor 8 kriteria ($C_1 - C_8$).

### A. Matriks Keputusan ($X$)
$$X = \begin{bmatrix}
x_{11} & x_{12} & \dots & x_{1n} \\
x_{21} & x_{22} & \dots & x_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
x_{m1} & x_{m2} & \dots & x_{mn}
\end{bmatrix}$$
dimana $x_{ij}$ adalah skor kandidat ke-$i$ pada kriteria ke-$j$ ($1.00 \le x_{ij} \le 5.00$).

### B. Normalisasi Matriks Euclidean ($R$)
$$r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{i=1}^m x_{ij}^2}}$$

### C. Matriks Ternormalisasi Terbobot ($V$)
Setiap kolom dikalikan dengan bobot agregasi AHP ($W_j$):
$$V_{ij} = r_{ij} \times W_j$$

### D. Solusi Ideal Positif ($A^+$) dan Solusi Ideal Negatif ($A^-$)
Karena seluruh 8 kriteria pada sistem ini bertipe **Benefit**:
$$A_j^+ = \max_{i} V_{ij} \quad (j = 1, 2, \dots, n)$$
$$A_j^- = \min_{i} V_{ij} \quad (j = 1, 2, \dots, n)$$

### E. Jarak Euclidean Terhadap Solusi Ideal ($D^+$ dan $D^-$)
Jarak kandidat ke-$i$ ke Solusi Ideal Positif ($D_i^+$):
$$D_i^+ = \sqrt{\sum_{j=1}^n (V_{ij} - A_j^+)^2}$$

Jarak kandidat ke-$i$ ke Solusi Ideal Negatif ($D_i^-$):
$$D_i^- = \sqrt{\sum_{j=1}^n (V_{ij} - A_j^-)^2}$$

### F. Nilai Kedekatan Relatif / Preferensi ($CC_i$)
$$CC_i = \frac{D_i^-}{D_i^+ + D_i^-}$$
dengan rentang nilai $0 \le CC_i \le 1$. Nilai $CC_i$ yang semakin mendekati 1 menunjukkan kandidat semakin mendekati kondisi ideal.

---

## 3. Threshold Kesiapan & Rekomendasi Intervensi Psikologis

### A. Pemetaan Status Kelayakan
Berdasarkan nilai kedekatan relatif ($CC_i$), kandidat dikelompokkan menjadi 3 kategori kesiapan:

| Rentang Nilai $CC_i$ | Status Kesiapan | Interpretasi Akses Penempatan |
| :---: | :---: | :--- |
| **$CC_i \ge 0.60$** | **Siap** | Kandidat memenuhi kesiapan psikologis penuh dan direkomendasikan untuk proses penempatan. |
| **$0.40 \le CC_i < 0.60$** | **Cukup Siap** | Kandidat secara umum siap, namun memerlukan pembekalan singkat pada kriteria pendukung. |
| **$CC_i < 0.40$** | **Perlu Pelatihan Khusus** | Kandidat belum siap dan wajib mengikuti program intervensi psikologis intensif. |

### B. Pemetaan Rekomendasi Program Intervensi
Bagi kandidat dengan status **Cukup Siap** atau **Perlu Pelatihan Khusus**, sistem melakukan analisis mikro pada setiap kriteria. Jika skor mentah kriteria $x_{ij} < 3.5$, maka sistem secara otomatis merekomendasikan program intervensi berikut:

| Kode | Nama Kriteria Psikologis | Rekomendasi Program Intervensi ($x_{ij} < 3.5$) |
| :---: | :--- | :--- |
| **C1** | Motivasi Kerja | Konseling Motivasi & Penetapan Tujuan (*Goal Setting*) |
| **C2** | Adaptasi Lintas Budaya | Pelatihan Lintas Budaya (*Cross-Cultural Understanding*) |
| **C3** | Etos Kerja & Kedisiplinan | Workshop Manajemen Waktu & Etos Kerja Profesional |
| **C4** | Pengelolaan Stres | Pelatihan Resolusi Konflik & Manajemen Stres |
| **C5** | Stabilitas Emosi | Sesi Terapi Regulasi Emosi (*Emotional Intelligence*) |
| **C6** | Kemandirian | Pelatihan Kemandirian & *Problem Solving* |
| **C7** | Ketahanan Mental | Penguatan Resiliensi & Ketahanan Mental |
| **C8** | Komunikasi Interpersonal | Pelatihan Komunikasi Asertif |

---

## 4. Analisis Sensitivitas (Sensitivity Analysis)

Analisis Sensitivitas dilakukan untuk menguji tingkat kestabilitas dan ketahanan (*robustness*) perankingan TOPSIS apabila terjadi fluktuasi/variasi pada bobot kriteria AHP.

### A. Re-normalisasi Bobot Proporsional
Jika bobot kriteria target $C_k$ diubah sebesar persentase $\Delta$ ($w_k \to w'_k$), maka bobot kriteria lainnya ($j \neq k$) dihitung ulang secara proporsional agar total sum tetap 1.0:
$$w'_j = w_j \times \left( \frac{1 - w'_k}{1 - w_k} \right) \quad (\text{untuk } j \neq k)$$
$$\sum_{j=1}^n w'_j = 1.0$$

### B. Koefisien Korelasi Peringkat Spearman ($\rho$)
Kestabilan perankingan antara skenario dasar (*Base*) dan skenario variasi diukur menggunakan Korelasi Spearman ($\rho$):
$$\rho = 1 - \frac{6 \sum_{i=1}^m d_i^2}{m(m^2 - 1)}$$
dimana $d_i$ adalah selisih peringkat kandidat ke-$i$ antara skenario *Base* dan skenario variasi.

| Rentang Nilai $\rho$ | Status Stabilitas Perankingan |
| :---: | :--- |
| **$\rho \ge 0.95$** | **Sangat Stabil** (Perankingan tidak terpengaruh variasi bobot) |
| **$0.80 \le \rho < 0.95$** | **Stabil** (Hanya terjadi pergeseran kecil pada kandidat dengan $CC_i$ yang berdekatan) |
| **$0.65 \le \rho < 0.80$** | **Cukup Modifikasi** (Terjadi pergeseran peringkat beberapa kandidat) |
| **$\rho < 0.65$** | **Sensitif / Berubah** (Perankingan sangat peka terhadap bobot kriteria ini) |

