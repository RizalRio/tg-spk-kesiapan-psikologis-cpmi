from django.contrib import admin
from .models import User, Kriteria, PairwiseAHP, CPMI, SkorCPMI, HasilTopsis

admin.site.register(User)
admin.site.register(Kriteria)
admin.site.register(PairwiseAHP)
admin.site.register(CPMI)
admin.site.register(SkorCPMI)
admin.site.register(HasilTopsis)