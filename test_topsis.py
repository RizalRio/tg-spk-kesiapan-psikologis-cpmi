# test_topsis.py
import numpy as np
from services.topsis_calculator import TOPSISCalculator

# Dummy data: 3 Alternatif, 8 Kriteria
dummy_skor = [
    [4.60, 4.70, 4.90, 4.60, 3.25, 4.70, 5.00, 4.17],
    [4.90, 4.70, 4.70, 5.00, 3.25, 4.80, 4.80, 5.00],
    [3.40, 3.30, 3.20, 3.20, 3.35, 3.20, 3.20, 1.33]
]

# Dummy bobot AHP (sudah diagregasi dari pakar)
dummy_bobot = [0.20, 0.14, 0.20, 0.09, 0.11, 0.07, 0.06, 0.12]

print("Menjalankan Simulasi TOPSIS...")

# Inisialisasi class
topsis = TOPSISCalculator(dummy_skor, dummy_bobot)

# Eksekusi kalkulasi
hasil = topsis.calculate()

# Cetak hasil
print("-------------------------------------------------")
print("Jarak Positif (D+) :", np.round(hasil['jarak_positif'], 3))
print("Jarak Negatif (D-) :", np.round(hasil['jarak_negatif'], 3))
print("Nilai Preferensi (CCi):", np.round(hasil['nilai_preferensi'], 3))
print("-------------------------------------------------")