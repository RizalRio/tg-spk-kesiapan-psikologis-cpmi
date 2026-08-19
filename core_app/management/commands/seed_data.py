import numpy as np
from django.core.management.base import BaseCommand
from django.db import transaction
from core_app.models import User, Kriteria, PairwiseAHP, CPMI, SkorCPMI, HasilTopsis

class Command(BaseCommand):
    help = 'Seeder data uji coba untuk SPK CPMI AHP-TOPSIS'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Memulai proses seeding data...'))

        with transaction.atomic():
            # -------------------------------------------------------------
            # 1. SEEDING HAK AKSES USERS
            # -------------------------------------------------------------
            self.stdout.write('1. Membuat akun pengguna (Admin & Pakar)...')
            
            # Admin / Superuser
            admin_user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'nama_lengkap': 'Administrator P3MI',
                    'role': 'Admin',
                    'is_staff': True,
                    'is_superuser': True
                }
            )
            admin_user.set_password('adminpassword')
            admin_user.save()

            # Pakar 1
            pakar1, created = User.objects.get_or_create(
                username='pakar1',
                defaults={
                    'nama_lengkap': 'Dr. Anita Rahma, M.Psi., Psikolog',
                    'role': 'Pakar',
                    'is_staff': False,
                    'is_superuser': False
                }
            )
            pakar1.set_password('pakarpassword')
            pakar1.save()

            # Pakar 2
            pakar2, created = User.objects.get_or_create(
                username='pakar2',
                defaults={
                    'nama_lengkap': 'Budi Perkasa, S.Psi., HRD',
                    'role': 'Pakar',
                    'is_staff': False,
                    'is_superuser': False
                }
            )
            pakar2.set_password('pakarpassword')
            pakar2.save()

            self.stdout.write(self.style.SUCCESS('   [OK] 3 User berhasil dibuat.'))

            # -------------------------------------------------------------
            # 2. SEEDING KRITERIA MASTER (C1 - C8)
            # -------------------------------------------------------------
            self.stdout.write('2. Membuat data 8 Master Kriteria Psikologis...')
            kriteria_data = [
                ('C1', 'Motivasi Kerja'),
                ('C2', 'Adaptasi Lintas Budaya'),
                ('C3', 'Etos Kerja & Kedisiplinan'),
                ('C4', 'Pengelolaan Stres'),
                ('C5', 'Stabilitas Emosi'),
                ('C6', 'Kemandirian'),
                ('C7', 'Ketahanan Mental'),
                ('C8', 'Komunikasi Interpersonal'),
            ]

            kriteria_objs = {}
            for kode, nama in kriteria_data:
                k_obj, _ = Kriteria.objects.get_or_create(
                    kode_kriteria=kode,
                    defaults={'nama_kriteria': nama, 'tipe': 'Benefit'}
                )
                k_obj.nama_kriteria = nama
                k_obj.save()
                kriteria_objs[kode] = k_obj

            self.stdout.write(self.style.SUCCESS('   [OK] 8 Master Kriteria berhasil dibuat.'))

            # -------------------------------------------------------------
            # 3. SEEDING PAIRWISE AHP UNTUK PAKAR (28 Pasang)
            # -------------------------------------------------------------
            self.stdout.write('3. Mengisi matriks perbandingan berpasangan AHP Pakar...')
            
            # Matriks nilai perbandingan berpasangan konsisten untuk Pakar 1 (Skala Saaty)
            # Pasangan (C_i, C_j) -> nilai
            pairwise_pakar1 = {
                ('C1', 'C2'): 1.5, ('C1', 'C3'): 1.0, ('C1', 'C4'): 2.0, ('C1', 'C5'): 2.0, ('C1', 'C6'): 3.0, ('C1', 'C7'): 3.0, ('C1', 'C8'): 2.0,
                ('C2', 'C3'): 0.7, ('C2', 'C4'): 1.5, ('C2', 'C5'): 1.5, ('C2', 'C6'): 2.0, ('C2', 'C7'): 2.0, ('C2', 'C8'): 1.5,
                ('C3', 'C4'): 2.0, ('C3', 'C5'): 2.0, ('C3', 'C6'): 3.0, ('C3', 'C7'): 3.0, ('C3', 'C8'): 2.0,
                ('C4', 'C5'): 1.0, ('C4', 'C6'): 1.5, ('C4', 'C7'): 1.5, ('C4', 'C8'): 1.0,
                ('C5', 'C6'): 1.5, ('C5', 'C7'): 1.5, ('C5', 'C8'): 1.0,
                ('C6', 'C7'): 1.0, ('C6', 'C8'): 0.7,
                ('C7', 'C8'): 0.7
            }

            # Matriks nilai perbandingan berpasangan konsisten untuk Pakar 2
            pairwise_pakar2 = {
                ('C1', 'C2'): 1.2, ('C1', 'C3'): 0.9, ('C1', 'C4'): 1.8, ('C1', 'C5'): 1.8, ('C1', 'C6'): 2.5, ('C1', 'C7'): 2.5, ('C1', 'C8'): 1.8,
                ('C2', 'C3'): 0.8, ('C2', 'C4'): 1.4, ('C2', 'C5'): 1.4, ('C2', 'C6'): 2.0, ('C2', 'C7'): 2.0, ('C2', 'C8'): 1.4,
                ('C3', 'C4'): 1.8, ('C3', 'C5'): 1.8, ('C3', 'C6'): 2.5, ('C3', 'C7'): 2.5, ('C3', 'C8'): 1.8,
                ('C4', 'C5'): 1.0, ('C4', 'C6'): 1.4, ('C4', 'C7'): 1.4, ('C4', 'C8'): 1.0,
                ('C5', 'C6'): 1.4, ('C5', 'C7'): 1.4, ('C5', 'C8'): 1.0,
                ('C6', 'C7'): 1.0, ('C6', 'C8'): 0.8,
                ('C7', 'C8'): 0.8
            }

            def seed_pairwise_for_pakar(pakar_user, pairwise_dict):
                codes = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8']
                # Diagonal
                for c in codes:
                    PairwiseAHP.objects.update_or_create(
                        id_user=pakar_user,
                        kriteria_baris=kriteria_objs[c],
                        kriteria_kolom=kriteria_objs[c],
                        defaults={'nilai_perbandingan': 1.0}
                    )
                # Off-diagonal
                for i in range(len(codes)):
                    for j in range(i + 1, len(codes)):
                        c1, c2 = codes[i], codes[j]
                        val = pairwise_dict.get((c1, c2), 1.0)
                        # Forward
                        PairwiseAHP.objects.update_or_create(
                            id_user=pakar_user,
                            kriteria_baris=kriteria_objs[c1],
                            kriteria_kolom=kriteria_objs[c2],
                            defaults={'nilai_perbandingan': val}
                        )
                        # Reciprocal
                        PairwiseAHP.objects.update_or_create(
                            id_user=pakar_user,
                            kriteria_baris=kriteria_objs[c2],
                            kriteria_kolom=kriteria_objs[c1],
                            defaults={'nilai_perbandingan': 1.0 / val}
                        )

            seed_pairwise_for_pakar(pakar1, pairwise_pakar1)
            seed_pairwise_for_pakar(pakar2, pairwise_pakar2)
            self.stdout.write(self.style.SUCCESS('   [OK] Data Pairwise AHP Pakar 1 & 2 berhasil disimpan.'))

            # -------------------------------------------------------------
            # 4. SEEDING KANDIDAT CPMI & SKOR KRITERIA
            # -------------------------------------------------------------
            self.stdout.write('4. Membuat 5 Kandidat CPMI Uji Coba beserta skornya...')
            
            cpmi_samples = [
                {
                    'kode': 'PMI-001', 'nama': 'Siti Handayani', 'jk': 'P',
                    'skor': {'C1': 4.60, 'C2': 4.70, 'C3': 4.90, 'C4': 4.60, 'C5': 4.25, 'C6': 4.70, 'C7': 5.00, 'C8': 4.50}
                },
                {
                    'kode': 'PMI-002', 'nama': 'Rudi Hermawan', 'jk': 'L',
                    'skor': {'C1': 4.90, 'C2': 4.70, 'C3': 4.70, 'C4': 5.00, 'C5': 4.25, 'C6': 4.80, 'C7': 4.80, 'C8': 5.00}
                },
                {
                    'kode': 'PMI-003', 'nama': 'Dewi Lestari', 'jk': 'P',
                    'skor': {'C1': 3.80, 'C2': 3.70, 'C3': 3.90, 'C4': 3.60, 'C5': 3.75, 'C6': 3.80, 'C7': 3.90, 'C8': 3.70}
                },
                {
                    'kode': 'PMI-004', 'nama': 'Agus Setiawan', 'jk': 'L',
                    'skor': {'C1': 3.40, 'C2': 3.30, 'C3': 3.20, 'C4': 2.80, 'C5': 2.50, 'C6': 3.20, 'C7': 3.20, 'C8': 3.10}
                },
                {
                    'kode': 'PMI-005', 'nama': 'Rina Astuti', 'jk': 'P',
                    'skor': {'C1': 4.00, 'C2': 2.90, 'C3': 3.80, 'C4': 3.10, 'C5': 3.00, 'C6': 3.50, 'C7': 3.20, 'C8': 3.00}
                },
            ]

            # Bersihkan hasil TOPSIS lama jika ada
            HasilTopsis.objects.all().delete()

            for sample in cpmi_samples:
                cpmi_obj, _ = CPMI.objects.update_or_create(
                    kode_cpmi=sample['kode'],
                    defaults={
                        'nama_lengkap': sample['nama'],
                        'jenis_kelamin': sample['jk']
                    }
                )

                for kode_k, nilai_val in sample['skor'].items():
                    SkorCPMI.objects.update_or_create(
                        id_cpmi=cpmi_obj,
                        id_kriteria=kriteria_objs[kode_k],
                        defaults={'nilai': nilai_val}
                    )

            self.stdout.write(self.style.SUCCESS('   [OK] 5 Kandidat CPMI beserta skor kriteria berhasil dibuat.'))

        self.stdout.write(self.style.SUCCESS('\n=== PROSES SEEDING SELESAI DENGAN SUKSES ==='))
