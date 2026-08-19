import numpy as np

class TOPSISCalculator:
    def __init__(self, matriks_keputusan, bobot_kriteria, is_benefit=None):
        """
        matriks_keputusan: list of list / array 2D (m alternatif x n kriteria)
        bobot_kriteria: list 1D (n kriteria)
        """
        # Konversi ke float untuk memastikan presisi komputasi
        self.matrix = np.array(matriks_keputusan, dtype=float)
        self.weights = np.array(bobot_kriteria, dtype=float)
        
        # Karena di dokumen skripsi ke-8 kriteria adalah Benefit
        if is_benefit is None:
            self.is_benefit = np.ones(len(self.weights), dtype=bool)
        else:
            self.is_benefit = np.array(is_benefit, dtype=bool)

    def calculate(self):
        # ---------------------------------------------------------
        # LANGKAH 1 & 2: Normalisasi Matriks (Euclidean)
        # ---------------------------------------------------------
        # Kuadratkan matriks, jumlahkan secara vertikal (per kolom / axis=0), lalu akar
        # Bentuk pembagi harus berupa array 1D sebanyak 8 elemen kriteria
        pembagi = np.sqrt(np.sum(self.matrix ** 2, axis=0))
        
        # Pengaman: Cegah pembagian dengan nol (Division by Zero)
        pembagi[pembagi == 0] = 1e-10
        
        # Array 2D dibagi Array 1D (Numpy akan melakukan broadcasting secara otomatis per kolom)
        matriks_r = self.matrix / pembagi
        
        # ---------------------------------------------------------
        # LANGKAH 3: Matriks Ternormalisasi Terbobot (V)
        # ---------------------------------------------------------
        matriks_v = matriks_r * self.weights
        
        # ---------------------------------------------------------
        # LANGKAH 4: Solusi Ideal Positif (A+) dan Negatif (A-)
        # ---------------------------------------------------------
        a_plus = np.zeros(len(self.weights))
        a_min = np.zeros(len(self.weights))
        
        for j in range(len(self.weights)):
            if self.is_benefit[j]:
                a_plus[j] = np.max(matriks_v[:, j])  # Nilai maksimum di kolom j
                a_min[j] = np.min(matriks_v[:, j])   # Nilai minimum di kolom j
            else:
                a_plus[j] = np.min(matriks_v[:, j])
                a_min[j] = np.max(matriks_v[:, j])
                
        # ---------------------------------------------------------
        # LANGKAH 5: Hitung Jarak Euclidean (D+ dan D-)
        # ---------------------------------------------------------
        # Kurangi setiap sel dengan solusi ideal, kuadratkan, 
        # jumlahkan per baris/kandidat (axis=1), lalu akar
        d_plus = np.sqrt(np.sum((matriks_v - a_plus) ** 2, axis=1))
        d_min = np.sqrt(np.sum((matriks_v - a_min) ** 2, axis=1))
        
        # ---------------------------------------------------------
        # LANGKAH 6: Nilai Kedekatan Relatif / Preferensi (CCi)
        # ---------------------------------------------------------
        penyebut = d_plus + d_min
        penyebut[penyebut == 0] = 1e-10  # Pengaman
        
        cc_i = d_min / penyebut
        
        return {
            'jarak_positif': d_plus.tolist(),
            'jarak_negatif': d_min.tolist(),
            'nilai_preferensi': cc_i.tolist()
        }