# core/urls.py
from django.contrib import admin  #  Add this missing line!
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('shop.urls')),
]