from django.contrib import admin
from .models import Dataset, Profile


admin.site.register(Dataset)
admin.site.register(Profile)

from django.contrib import admin
from .models import Payment

admin.site.register(Payment)