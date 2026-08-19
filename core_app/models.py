from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

# 1. Entitas USERS (Meng-extend bawaan Django untuk autentikasi)
class User(AbstractUser):
    ROLE_CHOICES = (
        ('Admin', 'Admin / P3MI'),
        ('Pakar', 'Pakar Psikolog / HRD'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='Admin')
    nama_lengkap = models.CharField(max_length=150)

    def __str__(self):
        return f"{self.username} - {self.role}"

# 2. Entitas KRITERIA
class Kriteria(models.Model):
    kode_kriteria = models.CharField(max_length=10, unique=True)
    nama_kriteria = models.CharField(max_length=100)
    tipe = models.CharField(max_length=10, default='Benefit') # Semua kriteria adalah benefit
    bobot_agregasi = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)

    def __str__(self):
        return f"{self.kode_kriteria} - {self.nama_kriteria}"

# 3. Entitas PAIRWISE_AHP
class PairwiseAHP(models.Model):
    # Menyimpan preferensi nilai perbandingan skala Saaty (1-9) yang diinputkan oleh pakar
    id_user = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'Pakar'})
    kriteria_baris = models.ForeignKey(Kriteria, related_name='pairwise_baris', on_delete=models.CASCADE)
    kriteria_kolom = models.ForeignKey(Kriteria, related_name='pairwise_kolom', on_delete=models.CASCADE)
    nilai_perbandingan = models.FloatField()

    class Meta:
        unique_together = ('id_user', 'kriteria_baris', 'kriteria_kolom')

# 4. Entitas CPMI
class CPMI(models.Model):
    # Menyimpan identitas alternatif keputusan[cite: 1]
    kode_cpmi = models.CharField(max_length=20, unique=True)
    nama_lengkap = models.CharField(max_length=150)
    jenis_kelamin = models.CharField(max_length=20, choices=(('L', 'Laki-laki'), ('P', 'Perempuan')))

    def __str__(self):
        return self.kode_cpmi

# 5. Entitas SKOR_CPMI
class SkorCPMI(models.Model):
    # Representasi digital Matriks Keputusan Awal algoritma TOPSIS
    id_cpmi = models.ForeignKey(CPMI, on_delete=models.CASCADE)
    id_kriteria = models.ForeignKey(Kriteria, on_delete=models.CASCADE)
    # Skor kriteria memiliki rentang 1.00 - 5.00
    nilai = models.DecimalField(
        max_digits=4, 
        decimal_places=2,
        validators=[MinValueValidator(0.00), MaxValueValidator(5.00)]
    )

    class Meta:
        unique_together = ('id_cpmi', 'id_kriteria')

# 6. Entitas HASIL_TOPSIS
class HasilTopsis(models.Model):
    # Entitas keluaran yang merekam hasil kalkulasi akhir sistem
    id_cpmi = models.OneToOneField(CPMI, on_delete=models.CASCADE)
    jarak_positif = models.DecimalField(max_digits=10, decimal_places=4)
    jarak_negatif = models.DecimalField(max_digits=10, decimal_places=4)
    nilai_preferensi = models.DecimalField(max_digits=10, decimal_places=4)
    peringkat = models.PositiveIntegerField()
    status_kesiapan = models.CharField(max_length=50)