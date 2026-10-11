from django.contrib import admin
from django.urls import path,include
from tenant_api import urls
from .config import ninja

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', ninja.api.urls)
]
