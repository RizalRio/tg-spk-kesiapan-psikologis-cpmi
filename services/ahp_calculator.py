# services/ahp_calculator.py
import numpy as np

class AHPCalculator:
    def __init__(self, matrix):
        """
        Inisialisasi kelas dengan matriks perbandingan berpasangan (pairwise comparison).
        """
        self.matrix = np.array(matrix, dtype=float)
        self.n = self.matrix.shape[0]
        
        # Random Index (RI) standar untuk n = 1 sampai 10
        self.RI_DICT = {
            1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12, 
            6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49
        }
        
        if self.n not in self.RI_DICT:
            raise ValueError("Ukuran matriks di luar jangkauan Random Index standar.")
        
        self.ri = self.RI_DICT[self.n]
        self.weights = None
        self.cr = None
        self.is_consistent = False

    def calculate(self):
        """
        Menjalankan seluruh alur perhitungan algoritma AHP.
        """
        # 1. Normalisasi Matriks (r_ij = a_ij / sum(a_ij))
        col_sums = self.matrix.sum(axis=0)
        normalized_matrix = self.matrix / col_sums
        
        # 2. Menghitung Bobot Prioritas / Priority Vector (W_i = rata-rata baris r_ij)
        self.weights = normalized_matrix.mean(axis=1)
        
        # 3. Menghitung Weighted Sum Vector (WSV_i = sum(a_ij * W_j))
        wsv = self.matrix.dot(self.weights)
        
        # 4. Menghitung Consistency Vector (CV_i = WSV_i / W_i)
        cv = wsv / self.weights
        
        # 5. Menghitung Nilai Eigen Maksimum (lambda_max = rata-rata CV_i)
        lambda_max = cv.mean()
        
        # 6. Menghitung Consistency Index (CI)
        ci = (lambda_max - self.n) / (self.n - 1)
        
        # 7. Menghitung Consistency Ratio (CR)
        self.cr = ci / self.ri
        self.is_consistent = self.cr <= 0.1
        
        return {
            "weights": self.weights,
            "lambda_max": lambda_max,
            "ci": ci,
            "cr": self.cr,
            "is_consistent": self.is_consistent
        }
    pass

# services/ahp_calculator.py (Review kembali bagian ini)
def agregasi_bobot_pakar(list_bobot_pakar):
    """
    Menghitung rata-rata bobot dari beberapa pakar.
    Input: [[w1, w2...], [w1, w2...], [w1, w2...]]
    """
    matriks_bobot = np.array(list_bobot_pakar)
    return np.mean(matriks_bobot, axis=0)