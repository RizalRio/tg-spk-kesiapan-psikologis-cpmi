from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Count

from services.topsis_calculator import TOPSISCalculator
from .models import CPMI, HasilTopsis, User, Kriteria, SkorCPMI, PairwiseAHP
from django.db import transaction
import pandas as pd
from django.contrib import messages
import numpy as np
import csv
from services.ahp_calculator import AHPCalculator, agregasi_bobot_pakar
from services.sensitivity_calculator import SensitivityCalculator

def login_view(request):
    # Jika user sudah login, arahkan sesuai role
    if request.user.is_authenticated:
        return redirect_based_on_role(request.user)

    form = AuthenticationForm() # Inisialisasi form kosong untuk method GET
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect_based_on_role(user)
        else:
            # Jika form tidak valid (salah password/username), tampilkan pesan error
            messages.error(request, 'Username atau password salah. Silakan coba lagi.')
            
    # Selalu kirimkan konteks ke template
    return render(request, 'auth/login.html', {'form': form})

def redirect_based_on_role(user):
    """Fungsi helper untuk mendistribusikan akses sesuai RBAC."""
    if user.role == 'Admin':
        return redirect('dashboard_admin')
    elif user.role == 'Pakar':
        return redirect('dashboard_pakar')
    return redirect('login')

def logout_view(request):
    logout(request)
    return redirect('login')

# --- Placeholder untuk Views Dashboard ---
@login_required(login_url='login')
def dashboard_admin(request):
    # Proteksi tambahan: Pastikan hanya pengguna ber-role 'Admin' yang bisa mengakses
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    # Mengambil data dasar dari database
    total_cpmi = CPMI.objects.count()
    
    # PERBAIKAN DI SINI: Gunakan '-id' alih-alih '-id_cpmi'
    daftar_cpmi = CPMI.objects.all().order_by('-id')[:5] 
    
    total_user = User.objects.count()

    # --- LOGIKA UNTUK GRAFIK CHART.JS ---
    hasil_topsis = HasilTopsis.objects.all()
    
    jml_siap = hasil_topsis.filter(status_kesiapan="Siap").count()
    jml_cukup = hasil_topsis.filter(status_kesiapan="Cukup Siap").count()
    jml_kurang = hasil_topsis.filter(status_kesiapan="Perlu Pelatihan Khusus").count()
    
    is_calculated = hasil_topsis.exists()

    context = {
        'total_cpmi': total_cpmi,
        'daftar_cpmi': daftar_cpmi,
        'total_user': total_user,
        'nama_admin': request.user.nama_lengkap,
        'jml_siap': jml_siap,
        'jml_cukup': jml_cukup,
        'jml_kurang': jml_kurang,
        'is_calculated': is_calculated
    }
    
    return render(request, 'dashboard/admin.html', context)

@login_required(login_url='login')
def import_data_cpmi(request):
    # Proteksi role Admin
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    if request.method == 'POST' and request.FILES.get('file_data'):
        excel_file = request.FILES['file_data']
        
        try:
            # Membaca file menggunakan pandas (mendukung .csv atau .xlsx)
            if excel_file.name.endswith('.csv'):
                df = pd.read_csv(excel_file)
            else:
                df = pd.read_excel(excel_file)

            # Membuka transaksi database yang aman
            with transaction.atomic():
                for index, row in df.iterrows():
                    # 1. Simpan atau perbarui data CPMI
                    cpmi_obj, created = CPMI.objects.update_or_create(
                        kode_cpmi=row['Kode PMI'],
                        defaults={
                            'nama_lengkap': row['Nama'],
                            'jenis_kelamin': row['Jenis Kelamin']
                        }
                    )
                    
                    # 2. Simpan 8 nilai Kriteria untuk CPMI tersebut
                    for i in range(1, 9):
                        kode_k = f'C{i}'
                        # Ambil objek kriteria dari database
                        kriteria_obj = Kriteria.objects.get(kode_kriteria=kode_k)
                        
                        SkorCPMI.objects.update_or_create(
                            id_cpmi=cpmi_obj,
                            id_kriteria=kriteria_obj,
                            defaults={'nilai': row[kode_k]}
                        )
            
            messages.success(request, f'Berhasil mengimpor {len(df)} data kandidat beserta skornya.')
            return redirect('dashboard_admin')
            
        except Kriteria.DoesNotExist:
            messages.error(request, 'Gagal: Pastikan 8 data Kriteria (C1-C8) sudah dibuat di sistem sebelum mengimpor skor.')
        except Exception as e:
            messages.error(request, f'Terjadi kesalahan format data: {str(e)}')
            
    return render(request, 'dashboard/import_cpmi.html')

@login_required(login_url='login')
def dashboard_pakar(request):
    if request.user.role != 'Pakar':
        return redirect('dashboard_admin')
        
    kriteria_list = list(Kriteria.objects.all().order_by('kode_kriteria'))
    n = len(kriteria_list)
    
    # Menarik seluruh data perbandingan milik pakar yang sedang login
    pairwise_data = PairwiseAHP.objects.filter(id_user=request.user)
    total_isian = pairwise_data.count()
    
    # Matriks penuh untuk 8 kriteria adalah 8x8 = 64 entri (termasuk diagonal)
    is_lengkap = total_isian == (n * n)
    status_isian = "Selesai" if is_lengkap else "Belum Lengkap"
    
    ahp_results = None
    kriteria_bobot = []

    # Jika pengisian lengkap, bangun matriks dan jalankan algoritma AHP
    if is_lengkap and n > 0:
        # Buat matriks kosong berukuran nxn
        matrix = np.zeros((n, n))
        
        # Peta indeks untuk memastikan urutan matriks konsisten (C1 ke C8)
        k_idx = {k.id: idx for idx, k in enumerate(kriteria_list)}
        
        # Mengisi matriks dari database
        for p in pairwise_data:
            i = k_idx[p.kriteria_baris.id]
            j = k_idx[p.kriteria_kolom.id]
            matrix[i][j] = p.nilai_perbandingan
            
        # Eksekusi Service Layer AHP
        try:
            kalkulator = AHPCalculator(matrix.tolist())
            ahp_results = kalkulator.calculate()
            
            # Gabungkan objek kriteria dengan bobotnya untuk ditampilkan di template
            kriteria_bobot = zip(kriteria_list, ahp_results['weights'])
        except Exception as e:
            ahp_results = {"error": str(e)}

    context = {
        'nama_pakar': request.user.nama_lengkap,
        'total_kriteria': n,
        'status_isian': status_isian,
        'ahp_results': ahp_results,
        'kriteria_bobot': kriteria_bobot,
    }
    return render(request, 'dashboard/pakar.html', context)

@login_required(login_url='login')
def input_pairwise(request):
    if request.user.role != 'Pakar':
        return redirect('dashboard_admin')
        
    kriteria_list = list(Kriteria.objects.all().order_by('kode_kriteria'))
    
    # 1. Menghasilkan 28 kombinasi
    # Ubah format menjadi list of dictionary agar Jinja2 di HTML bisa membaca 
    # 'pair.kriteria_baris' dan 'pair.kriteria_kolom'
    kombinasi_kriteria = []
    for i in range(len(kriteria_list)):
        for j in range(i + 1, len(kriteria_list)):
            kombinasi_kriteria.append({
                'kriteria_baris': kriteria_list[i],
                'kriteria_kolom': kriteria_list[j]
            })
            
    if request.method == 'POST':
        try:
            with transaction.atomic():
                
                # OPTIMASI: Simpan nilai diagonal utama (a_ii = 1.0) SEKALI SAJA di luar looping 28 kombinasi
                for k in kriteria_list:
                    PairwiseAHP.objects.update_or_create(
                        id_user=request.user, kriteria_baris=k, kriteria_kolom=k,
                        defaults={'nilai_perbandingan': 1.0}
                    )

                # Simpan hasil inputan pakar (28 pasang)
                for pair in kombinasi_kriteria:
                    k1 = pair['kriteria_baris']
                    k2 = pair['kriteria_kolom']
                    
                    # SINKRONISASI: Ubah prefix 'val_' menjadi 'nilai_' sesuai penamaan name di tag <select> HTML
                    input_name = f"nilai_{k1.id}_{k2.id}"
                    nilai_str = request.POST.get(input_name)
                    
                    if nilai_str:
                        # Karena value di tag <select> HTML kita sudah berbentuk angka desimal murni (misal "0.3333" atau "9"),
                        # kita bisa langsung menggunakan float() bawaan Python tanpa fungsi tambahan parse_saaty_value.
                        nilai_float = float(nilai_str)
                        
                        # Simpan a_ij (Arah maju)
                        PairwiseAHP.objects.update_or_create(
                            id_user=request.user, kriteria_baris=k1, kriteria_kolom=k2,
                            defaults={'nilai_perbandingan': nilai_float}
                        )
                        # Simpan a_ji (Arah resiprokal/kebalikan)
                        PairwiseAHP.objects.update_or_create(
                            id_user=request.user, kriteria_baris=k2, kriteria_kolom=k1,
                            defaults={'nilai_perbandingan': 1.0 / nilai_float}
                        )
                        
            messages.success(request, 'Matriks penilaian AHP berhasil disimpan.')
            return redirect('dashboard_pakar')
            
        except Exception as e:
            messages.error(request, f'Terjadi kesalahan saat menyimpan matriks: {str(e)}')

    # SINKRONISASI: Ubah context variable menjadi 'kombinasi_kriteria' sesuai perulangan {% for %} di HTML
    return render(request, 'dashboard/input_pairwise.html', {'kombinasi_kriteria': kombinasi_kriteria})

def parse_saaty_value(val_str):
    if '/' in val_str:
        num, den = val_str.split('/')
        return float(num) / float(den)
    return float(val_str)

@login_required(login_url='login')
def agregasi_ahp_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    pakar_list = User.objects.filter(role='Pakar')
    kriteria_list = list(Kriteria.objects.all().order_by('kode_kriteria'))
    n = len(kriteria_list)
    
    data_agregasi = []
    bobot_untuk_diagregasi = []

    for pakar in pakar_list:
        pairwise_data = PairwiseAHP.objects.filter(id_user=pakar)
        if pairwise_data.count() == (n * n):
            # Bangun Matriks
            matrix = np.zeros((n, n))
            k_idx = {k.id: idx for idx, k in enumerate(kriteria_list)}
            for p in pairwise_data:
                matrix[k_idx[p.kriteria_baris.id]][k_idx[p.kriteria_kolom.id]] = p.nilai_perbandingan
            
            # Hitung AHP Pakar ini
            calc = AHPCalculator(matrix.tolist())
            res = calc.calculate()
            
            if res['is_consistent']:
                bobot_untuk_diagregasi.append(res['weights'])
                data_agregasi.append({
                    'pakar': pakar.nama_lengkap,
                    'weights': res['weights'],
                    'cr': res['cr'],
                    'status': 'Konsisten'
                })
            else:
                data_agregasi.append({
                    'pakar': pakar.nama_lengkap,
                    'weights': None,
                    'cr': res['cr'],
                    'status': 'Tidak Konsisten'
                })

    # Jika Admin menekan tombol "Hitung Agregasi"
    if request.method == 'POST' and len(bobot_untuk_diagregasi) > 0:
        bobot_final = agregasi_bobot_pakar(bobot_untuk_diagregasi)
        
        # Simpan ke Database (Tabel Kriteria)
        with transaction.atomic():
            for i, kriteria in enumerate(kriteria_list):
                kriteria.bobot_agregasi = bobot_final[i]
                kriteria.save()
        
        messages.success(request, f"Berhasil melakukan agregasi dari {len(bobot_untuk_diagregasi)} pakar.")
        return redirect('agregasi_ahp')

    context = {
        'data_agregasi': data_agregasi,
        'kriteria_list': kriteria_list,
        'bisa_agregasi': len(bobot_untuk_diagregasi) >= 1 # Minimal 1 pakar konsisten
    }
    return render(request, 'dashboard/agregasi_ahp.html', context)

@login_required(login_url='login')
def perangkingan_topsis_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    # 1. Ambil Bobot Final dari tabel Kriteria
    kriteria_list = list(Kriteria.objects.all().order_by('kode_kriteria'))
    # Validasi apakah agregasi sudah dilakukan (bobot tidak boleh None/0)
    if any(k.bobot_agregasi is None for k in kriteria_list):
        messages.error(request, "Gagal: Bobot agregasi belum lengkap. Lakukan agregasi AHP terlebih dahulu.")
        return redirect('agregasi_ahp')
        
    bobot_final = [float(k.bobot_agregasi) for k in kriteria_list]

    # 2. Ambil Matriks Keputusan dari tabel SkorCPMI
    cpmi_list = list(CPMI.objects.all().order_by('kode_cpmi'))
    matriks_keputusan = []
    
    for kandidat in cpmi_list:
        skor_kandidat = SkorCPMI.objects.filter(id_cpmi=kandidat).order_by('id_kriteria__kode_kriteria')
        baris_skor = [float(s.nilai) for s in skor_kandidat]
        matriks_keputusan.append(baris_skor)

    hasil_perhitungan = None

    # Jika Admin menekan tombol Eksekusi TOPSIS
    if request.method == 'POST' and len(matriks_keputusan) > 0:
        kalkulator = TOPSISCalculator(matriks_keputusan, bobot_final)
        hasil_mentah = kalkulator.calculate()
        
        # Ekstrak array hasil
        jarak_positif = hasil_mentah['jarak_positif']
        jarak_negatif = hasil_mentah['jarak_negatif']
        nilai_preferensi = hasil_mentah['nilai_preferensi']
        
        # Gabungkan data untuk proses perankingan (Sort descending berdasarkan CC_i)
        data_ranking = []
        for idx, kandidat in enumerate(cpmi_list):
            data_ranking.append({
                'kandidat': kandidat,
                'd_plus': jarak_positif[idx],
                'd_min': jarak_negatif[idx],
                'cc_i': nilai_preferensi[idx]
            })
            
        # Urutkan dari yang terbesar ke terkecil
        data_ranking.sort(key=lambda x: x['cc_i'], reverse=True)
        
        # Simpan ke Database
        with transaction.atomic():
            # Kosongkan tabel hasil sebelumnya jika ada perhitungan ulang
            HasilTopsis.objects.all().delete()
            
            for rank, item in enumerate(data_ranking, start=1):
                # Logika penentuan status kelayakan baru
                if item['cc_i'] >= 0.60:
                    status = "Siap"
                elif item['cc_i'] >= 0.40:
                    status = "Cukup Siap"
                else:
                    status = "Perlu Pelatihan Khusus"
                    
                HasilTopsis.objects.create(
                    id_cpmi=item['kandidat'],
                    jarak_positif=item['d_plus'],
                    jarak_negatif=item['d_min'],
                    nilai_preferensi=item['cc_i'],
                    peringkat=rank,
                    status_kesiapan=status
                )
        
        messages.success(request, "Komputasi TOPSIS berhasil. Peringkat telah diperbarui.")
        return redirect('hasil_topsis')

    return render(request, 'dashboard/eksekusi_topsis.html', {
        'total_kandidat': len(cpmi_list),
        'total_kriteria': len(kriteria_list)
    })

@login_required(login_url='login')
def hasil_topsis_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')
        
    daftar_hasil = HasilTopsis.objects.all().select_related('id_cpmi').order_by('peringkat')
    return render(request, 'dashboard/hasil_topsis.html', {'daftar_hasil': daftar_hasil})

@login_required(login_url='login')
def export_csv_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    # Siapkan response HTTP sebagai file CSV yang bisa diunduh
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="Laporan_Kesiapan_CPMI.csv"'
    
    # Inisialisasi penulis CSV
    writer = csv.writer(response)
    
    # Tulis baris pertama sebagai Header (Judul Kolom)
    writer.writerow(['Peringkat', 'Kode PMI', 'Nama Lengkap', 'Jarak D+', 'Jarak D-', 'Nilai CCi', 'Status Kelayakan'])
    
    # Ambil data hasil TOPSIS dari database, diurutkan dari peringkat 1
    daftar_hasil = HasilTopsis.objects.all().select_related('id_cpmi').order_by('peringkat')
    
    # Lakukan perulangan untuk memasukkan data setiap kandidat ke dalam baris CSV
    for hasil in daftar_hasil:
        writer.writerow([
            hasil.peringkat,
            hasil.id_cpmi.kode_cpmi,
            hasil.id_cpmi.nama_lengkap,
            round(float(hasil.jarak_positif), 4),
            round(float(hasil.jarak_negatif), 4),
            round(float(hasil.nilai_preferensi), 4),
            hasil.status_kesiapan
        ])
        
    return response

@login_required(login_url='login')
def rekomendasi_intervensi_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    # Kamus pemetaan rekomendasi program berdasarkan kode kriteria yang lemah
    # Sesuaikan teks program ini dengan teori psikologi di Bab 2 Skripsi Anda
    PROGRAM_INTERVENSI = {
        'C1': 'Konseling Motivasi & Penetapan Tujuan (Goal Setting)',
        'C2': 'Pelatihan Lintas Budaya (Cross-Cultural Understanding)',
        'C3': 'Workshop Manajemen Waktu & Etos Kerja Profesional',
        'C4': 'Pelatihan Resolusi Konflik & Manajemen Stres',
        'C5': 'Sesi Terapi Regulasi Emosi (Emotional Intelligence)',
        'C6': 'Pelatihan Kemandirian & Problem Solving',
        'C7': 'Penguatan Resiliensi & Ketahanan Mental',
        'C8': 'Pelatihan Komunikasi Asertif'
    }

    AMBANG_BATAS = 3.5  # Skor di bawah 3.5 dianggap sebagai kelemahan

    # Hanya ambil kandidat yang TIDAK berstatus "Siap"
    kandidat_kurang = HasilTopsis.objects.exclude(status_kesiapan='Siap').select_related('id_cpmi').order_by('peringkat')
    
    data_rekomendasi = []

    for hasil in kandidat_kurang:
        # Ambil skor mentah kandidat tersebut
        skor_kandidat = SkorCPMI.objects.filter(id_cpmi=hasil.id_cpmi).select_related('id_kriteria')
        
        kelemahan_list = []
        for skor in skor_kandidat:
            nilai = float(skor.nilai)
            if nilai < AMBANG_BATAS:
                kode = skor.id_kriteria.kode_kriteria
                kelemahan_list.append({
                    'kriteria': skor.id_kriteria.nama_kriteria,
                    'skor': nilai,
                    'program': PROGRAM_INTERVENSI.get(kode, 'Pendampingan Psikologis Umum')
                })
        
        # Jika ditemukan kelemahan, masukkan ke daftar tampilan
        if kelemahan_list:
            data_rekomendasi.append({
                'cpmi': hasil.id_cpmi,
                'status': hasil.status_kesiapan,
                'kelemahan': kelemahan_list
            })

    context = {
        'data_rekomendasi': data_rekomendasi
    }
    return render(request, 'dashboard/rekomendasi_intervensi.html', context)

@login_required(login_url='login')
def analisis_sensitivitas_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    kriteria_list = list(Kriteria.objects.all().order_by('kode_kriteria'))
    if any(k.bobot_agregasi is None for k in kriteria_list):
        messages.error(request, "Gagal: Bobot agregasi AHP belum lengkap. Lakukan agregasi terlebih dahulu.")
        return redirect('agregasi_ahp')

    bobot_final = [float(k.bobot_agregasi) for k in kriteria_list]
    cpmi_list = list(CPMI.objects.all().order_by('kode_cpmi'))

    if not cpmi_list:
        messages.warning(request, "Belum ada data kandidat CPMI. Silakan import data kandidat terlebih dahulu.")
        return redirect('import_cpmi')

    matriks_keputusan = []
    for kandidat in cpmi_list:
        skor_kandidat = SkorCPMI.objects.filter(id_cpmi=kandidat).order_by('id_kriteria__kode_kriteria')
        matriks_keputusan.append([float(s.nilai) for s in skor_kandidat])

    # Ambil index kriteria target dari query GET (default = 0 yaitu C1)
    target_idx = int(request.GET.get('kriteria_idx', 0))
    if target_idx < 0 or target_idx >= len(kriteria_list):
        target_idx = 0

    calc = SensitivityCalculator(matriks_keputusan, bobot_final, cpmi_list, kriteria_list)
    result = calc.run_full_analysis(target_idx)

    # Siapkan data untuk Chart.js di frontend
    # Chart.js dataset: label per CPMI, data per skenario
    chart_datasets = []
    colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16']
    
    scenarios = result['scenarios']
    scenario_labels = [f"{int(s['delta_percent']*100):+d}%" if s['delta_percent'] != 0 else "Base (0%)" for s in scenarios]

    for idx, cpmi in enumerate(cpmi_list):
        ranks_across_scenarios = []
        for scen in scenarios:
            ranks_across_scenarios.append(scen['rank_map'].get(cpmi.id, 0))
        
        chart_datasets.append({
            'label': f"{cpmi.kode_cpmi} - {cpmi.nama_lengkap}",
            'data': ranks_across_scenarios,
            'borderColor': colors[idx % len(colors)],
            'backgroundColor': colors[idx % len(colors)],
            'fill': False,
            'tension': 0.2
        })

    context = {
        'kriteria_list': kriteria_list,
        'target_idx': target_idx,
        'target_kriteria': kriteria_list[target_idx],
        'result': result,
        'scenario_labels': scenario_labels,
        'chart_datasets': chart_datasets,
        'scenarios': scenarios
    }
    return render(request, 'dashboard/analisis_sensitivitas.html', context)

# --- USER MANAGEMENT VIEWS ---
@login_required(login_url='login')
def user_management_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    query = request.GET.get('q', '').strip()
    users_qs = User.objects.all().order_by('-id')

    if query:
        users_qs = users_qs.filter(
            models.Q(username__icontains=query) | 
            models.Q(nama_lengkap__icontains=query)
        )

    total_users = User.objects.count()
    count_admin = User.objects.filter(role='Admin').count()
    count_pakar = User.objects.filter(role='Pakar').count()

    context = {
        'users': users_qs,
        'total_users': total_users,
        'count_admin': count_admin,
        'count_pakar': count_pakar,
        'query': query
    }
    return render(request, 'dashboard/user_management.html', context)

@login_required(login_url='login')
def user_create_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        nama_lengkap = request.POST.get('nama_lengkap', '').strip()
        role = request.POST.get('role', 'Pakar')
        password = request.POST.get('password', '').strip()

        if User.objects.filter(username=username).exists():
            messages.error(request, f"Gagal: Username '{username}' sudah digunakan.")
        elif not username or not password or not nama_lengkap:
            messages.error(request, "Gagal: Harap isi seluruh field yang wajib.")
        else:
            is_staff_val = True if role == 'Admin' else False
            new_user = User.objects.create(
                username=username,
                nama_lengkap=nama_lengkap,
                role=role,
                is_staff=is_staff_val
            )
            new_user.set_password(password)
            new_user.save()

            messages.success(request, f"Berhasil menambahkan pengguna baru: {nama_lengkap} ({role}).")
            return redirect('user_management')

    return render(request, 'dashboard/user_form.html', {'is_edit': False})

@login_required(login_url='login')
def user_edit_view(request, user_id):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    try:
        target_user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "Pengguna tidak ditemukan.")
        return redirect('user_management')

    if request.method == 'POST':
        nama_lengkap = request.POST.get('nama_lengkap', '').strip()
        role = request.POST.get('role', target_user.role)
        password = request.POST.get('password', '').strip()

        target_user.nama_lengkap = nama_lengkap
        target_user.role = role
        target_user.is_staff = True if role == 'Admin' else False

        if password:
            target_user.set_password(password)

        target_user.save()
        messages.success(request, f"Berhasil memperbarui data pengguna: {target_user.username}.")
        return redirect('user_management')

    return render(request, 'dashboard/user_form.html', {'is_edit': True, 'target_user': target_user})

@login_required(login_url='login')
def user_delete_view(request, user_id):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    if request.user.id == user_id:
        messages.error(request, "Gagal: Anda tidak dapat menghapus akun Anda sendiri yang sedang terhubung.")
        return redirect('user_management')

    try:
        target_user = User.objects.get(id=user_id)
        uname = target_user.username
        target_user.delete()
        messages.success(request, f"Pengguna '{uname}' berhasil dihapus.")
    except User.DoesNotExist:
        messages.error(request, "Pengguna tidak ditemukan.")

    return redirect('user_management')

# --- MODUL CETAK LAPORAN VIEWS ---
@login_required(login_url='login')
def cetak_laporan_cpmi_view(request, cpmi_id):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    try:
        cpmi_obj = CPMI.objects.get(id=cpmi_id)
        hasil_topsis = HasilTopsis.objects.select_related('id_cpmi').get(id_cpmi=cpmi_obj)
    except (CPMI.DoesNotExist, HasilTopsis.DoesNotExist):
        messages.error(request, "Gagal: Data kandidat CPMI atau Hasil TOPSIS tidak ditemukan. Eksekusi TOPSIS terlebih dahulu.")
        return redirect('hasil_topsis')

    skor_list = SkorCPMI.objects.filter(id_cpmi=cpmi_obj).select_related('id_kriteria').order_by('id_kriteria__kode_kriteria')

    PROGRAM_INTERVENSI = {
        'C1': 'Konseling Motivasi & Penetapan Tujuan (Goal Setting)',
        'C2': 'Pelatihan Lintas Budaya (Cross-Cultural Understanding)',
        'C3': 'Workshop Manajemen Waktu & Etos Kerja Profesional',
        'C4': 'Pelatihan Resolusi Konflik & Manajemen Stres',
        'C5': 'Sesi Terapi Regulasi Emosi (Emotional Intelligence)',
        'C6': 'Pelatihan Kemandirian & Problem Solving',
        'C7': 'Penguatan Resiliensi & Ketahanan Mental',
        'C8': 'Pelatihan Komunikasi Asertif'
    }

    kelemahan_list = []
    for s in skor_list:
        nilai = float(s.nilai)
        if nilai < 3.5:
            kelemahan_list.append({
                'kode': s.id_kriteria.kode_kriteria,
                'nama': s.id_kriteria.nama_kriteria,
                'skor': nilai,
                'program': PROGRAM_INTERVENSI.get(s.id_kriteria.kode_kriteria, 'Pendampingan Psikologis Umum')
            })

    context = {
        'cpmi': cpmi_obj,
        'hasil': hasil_topsis,
        'skor_list': skor_list,
        'kelemahan_list': kelemahan_list
    }
    return render(request, 'dashboard/cetak_laporan_cpmi.html', context)

@login_required(login_url='login')
def cetak_laporan_rekap_view(request):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    kriteria_list = Kriteria.objects.all().order_by('kode_kriteria')
    daftar_hasil = HasilTopsis.objects.all().select_related('id_cpmi').order_by('peringkat')

    if not daftar_hasil.exists():
        messages.error(request, "Gagal: Belum ada data hasil komputasi TOPSIS untuk dicetak.")
        return redirect('hasil_topsis')

    jml_siap = daftar_hasil.filter(status_kesiapan='Siap').count()
    jml_cukup = daftar_hasil.filter(status_kesiapan='Cukup Siap').count()
    jml_kurang = daftar_hasil.filter(status_kesiapan='Perlu Pelatihan Khusus').count()

    context = {
        'kriteria_list': kriteria_list,
        'daftar_hasil': daftar_hasil,
        'jml_siap': jml_siap,
        'jml_cukup': jml_cukup,
        'jml_kurang': jml_kurang,
        'total': daftar_hasil.count()
    }
    return render(request, 'dashboard/cetak_laporan_rekap.html', context)

# --- CPMI DETAIL PROFILE & RADAR CHART VIEW ---
@login_required(login_url='login')
def cpmi_detail_view(request, cpmi_id):
    if request.user.role != 'Admin':
        return redirect('dashboard_pakar')

    try:
        cpmi_obj = CPMI.objects.get(id=cpmi_id)
    except CPMI.DoesNotExist:
        messages.error(request, "Pengguna / Kandidat CPMI tidak ditemukan.")
        return redirect('dashboard_admin')

    hasil_topsis = HasilTopsis.objects.filter(id_cpmi=cpmi_obj).first()
    skor_list = SkorCPMI.objects.filter(id_cpmi=cpmi_obj).select_related('id_kriteria').order_by('id_kriteria__kode_kriteria')

    PROGRAM_INTERVENSI = {
        'C1': 'Konseling Motivasi & Penetapan Tujuan (Goal Setting)',
        'C2': 'Pelatihan Lintas Budaya (Cross-Cultural Understanding)',
        'C3': 'Workshop Manajemen Waktu & Etos Kerja Profesional',
        'C4': 'Pelatihan Resolusi Konflik & Manajemen Stres',
        'C5': 'Sesi Terapi Regulasi Emosi (Emotional Intelligence)',
        'C6': 'Pelatihan Kemandirian & Problem Solving',
        'C7': 'Penguatan Resiliensi & Ketahanan Mental',
        'C8': 'Pelatihan Komunikasi Asertif'
    }

    radar_labels = []
    radar_scores = []
    benchmark_scores = []
    kelemahan_list = []

    for s in skor_list:
        kode = s.id_kriteria.kode_kriteria
        nama = s.id_kriteria.nama_kriteria
        nilai = float(s.nilai)

        radar_labels.append(f"{kode}: {nama}")
        radar_scores.append(nilai)
        benchmark_scores.append(4.0)

        if nilai < 3.5:
            kelemahan_list.append({
                'kode': kode,
                'nama': nama,
                'skor': nilai,
                'program': PROGRAM_INTERVENSI.get(kode, 'Pendampingan Psikologis Umum')
            })

    context = {
        'cpmi': cpmi_obj,
        'hasil': hasil_topsis,
        'skor_list': skor_list,
        'radar_labels': radar_labels,
        'radar_scores': radar_scores,
        'benchmark_scores': benchmark_scores,
        'kelemahan_list': kelemahan_list
    }
    return render(request, 'dashboard/cpmi_detail.html', context)


