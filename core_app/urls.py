# core_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-dashboard/', views.dashboard_admin, name='dashboard_admin'),
    path('pakar-dashboard/', views.dashboard_pakar, name='dashboard_pakar'),
    path('admin-dashboard/import/', views.import_data_cpmi, name='import_cpmi'),
    path('pakar-dashboard/pairwise/', views.input_pairwise, name='input_pairwise'),
    path('admin-dashboard/agregasi/', views.agregasi_ahp_view, name='agregasi_ahp'),
    path('admin-dashboard/eksekusi-topsis/', views.perangkingan_topsis_view, name='eksekusi_topsis'),
    path('admin-dashboard/hasil-perangkingan/', views.hasil_topsis_view, name='hasil_topsis'),
    path('admin-dashboard/cetak-laporan-csv/', views.export_csv_view, name='export_csv'),
    path('admin-dashboard/rekomendasi-intervensi/', views.rekomendasi_intervensi_view, name='rekomendasi_intervensi'),
    path('admin-dashboard/analisis-sensitivitas/', views.analisis_sensitivitas_view, name='analisis_sensitivitas'),
    path('admin-dashboard/users/', views.user_management_view, name='user_management'),
    path('admin-dashboard/users/create/', views.user_create_view, name='user_create'),
    path('admin-dashboard/users/<int:user_id>/edit/', views.user_edit_view, name='user_edit'),
    path('admin-dashboard/users/<int:user_id>/delete/', views.user_delete_view, name='user_delete'),
    path('admin-dashboard/cetak-laporan/<int:cpmi_id>/', views.cetak_laporan_cpmi_view, name='cetak_laporan_cpmi'),
    path('admin-dashboard/cetak-laporan-rekap/', views.cetak_laporan_rekap_view, name='cetak_laporan_rekap'),
    path('admin-dashboard/cpmi/<int:cpmi_id>/', views.cpmi_detail_view, name='cpmi_detail'),
]