from django.contrib import admin

# Register your models here.

from .models import Company, Member

admin.site.register(Company)
admin.site.register(Member)