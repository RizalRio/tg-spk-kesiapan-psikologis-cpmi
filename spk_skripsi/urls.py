# spk_skripsi/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin-django/', admin.site.urls), # Ubah rute bawaan agar tidak bentrok
    path("__reload__/", include("django_browser_reload.urls")),
    path('', include('core_app.urls')), # Daftarkan rute core_app
]