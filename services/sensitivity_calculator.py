import numpy as np
from services.topsis_calculator import TOPSISCalculator

class SensitivityCalculator:
    def __init__(self, matriks_keputusan, bobot_original, cpmi_list, kriteria_list):
        """
        matriks_keputusan: list 2D (m kandidat x n kriteria)
        bobot_original: list 1D (n kriteria)
        cpmi_list: list objek atau dict CPMI
        kriteria_list: list objek Kriteria (C1-C8)
        """
        self.matrix = np.array(matriks_keputusan, dtype=float)
        self.base_weights = np.array(bobot_original, dtype=float)
        self.cpmi_list = cpmi_list
        self.kriteria_list = kriteria_list
        self.n_kriteria = len(self.base_weights)
        self.m_kandidat = len(self.cpmi_list)

    def calculate_scenario(self, target_idx, delta_percent):
        """
        Menguji skenario perubahan bobot pada kriteria target_idx sebesar delta_percent (misal -0.20, +0.20).
        Fungsi ini melakukan re-normalisasi proporsional pada kriteria lainnya.
        """
        w_orig = self.base_weights.copy()
        target_w = w_orig[target_idx]

        # Hitung bobot baru kriteria target
        new_target_w = target_w * (1.0 + delta_percent)
        # Batasi bobot di rentang 0.01 - 0.90 agar realistis
        new_target_w = max(0.01, min(0.90, new_target_w))

        new_weights = np.zeros(self.n_kriteria)
        new_weights[target_idx] = new_target_w

        # Sisa bobot yang harus didistribusikan ke kriteria lain
        sum_other_orig = np.sum(w_orig) - target_w
        remaining_budget = 1.0 - new_target_w

        for j in range(self.n_kriteria):
            if j != target_idx:
                if sum_other_orig > 0:
                    new_weights[j] = w_orig[j] * (remaining_budget / sum_other_orig)
                else:
                    new_weights[j] = remaining_budget / (self.n_kriteria - 1)

        # Normalisasi akhir (pengaman presisi float agar sum = 1.0)
        new_weights = new_weights / np.sum(new_weights)

        # Jalankan komputasi TOPSIS dengan vector bobot baru
        topsis = TOPSISCalculator(self.matrix.tolist(), new_weights.tolist())
        res = topsis.calculate()

        # Susun data perankingan
        data_ranking = []
        for idx, kandidat in enumerate(self.cpmi_list):
            data_ranking.append({
                'cpmi_id': getattr(kandidat, 'id', idx),
                'kode': getattr(kandidat, 'kode_cpmi', f'CPMI-{idx+1}'),
                'nama': getattr(kandidat, 'nama_lengkap', f'Kandidat {idx+1}'),
                'cc_i': res['nilai_preferensi'][idx]
            })

        # Urutkan secara descending berdasarkan cc_i
        data_ranking.sort(key=lambda x: x['cc_i'], reverse=True)
        
        # Peta rangking: cpmi_id -> rank position (1..m)
        rank_map = {}
        for rank, item in enumerate(data_ranking, start=1):
            rank_map[item['cpmi_id']] = rank

        return {
            'delta_percent': delta_percent,
            'weights': new_weights.tolist(),
            'target_weight': new_target_w,
            'data_ranking': data_ranking,
            'rank_map': rank_map
        }

    def run_full_analysis(self, target_idx, deltas=None):
        """
        Menjalankan analisis sensitivitas lengkap untuk kriteria target_idx
        dengan sekumpulan skenario delta.
        """
        if deltas is None:
            deltas = [-0.50, -0.25, -0.10, 0.0, 0.10, 0.25, 0.50]

        # 1. Hitung Skenario Base (delta = 0.0)
        base_scenario = self.calculate_scenario(target_idx, 0.0)
        base_rank_map = base_scenario['rank_map']

        scenarios = []
        for d in deltas:
            scen = self.calculate_scenario(target_idx, d)
            
            # Hitung Korelasi Spearman dibanding Base
            spearman_rho = self._calculate_spearman(base_rank_map, scen['rank_map'])
            scen['spearman_rho'] = spearman_rho
            
            # Tentukan label status stabilitas
            if spearman_rho >= 0.95:
                scen['status_stabilitas'] = 'Sangat Stabil'
                scen['status_color'] = 'emerald'
            elif spearman_rho >= 0.80:
                scen['status_stabilitas'] = 'Stabil'
                scen['status_color'] = 'blue'
            elif spearman_rho >= 0.65:
                scen['status_stabilitas'] = 'Cukup Modifikasi'
                scen['status_color'] = 'amber'
            else:
                scen['status_stabilitas'] = 'Sensitif / Berubah'
                scen['status_color'] = 'rose'

            scenarios.append(scen)

        target_kriteria = self.kriteria_list[target_idx]

        return {
            'target_kriteria': target_kriteria,
            'target_idx': target_idx,
            'base_weights': self.base_weights.tolist(),
            'scenarios': scenarios,
            'deltas': deltas
        }

    def _calculate_spearman(self, base_rank_map, scenario_rank_map):
        """
        Menghitung Spearman Rank Correlation Coefficient (rho):
        rho = 1 - (6 * sum(d_i^2)) / (m * (m^2 - 1))
        """
        m = len(base_rank_map)
        if m <= 1:
            return 1.0

        d_sq_sum = 0.0
        for cpmi_id, base_rank in base_rank_map.items():
            scen_rank = scenario_rank_map.get(cpmi_id, base_rank)
            d = base_rank - scen_rank
            d_sq_sum += d ** 2

        rho = 1.0 - (6.0 * d_sq_sum) / (m * (m ** 2 - 1.0))
        return float(np.round(rho, 4))
