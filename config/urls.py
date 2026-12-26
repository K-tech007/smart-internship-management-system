from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Existing website
    path('', include('accounts.urls')),

    # Internship REST API (Lab 07)
    path('', include('internships.urls')),

    # DRF Browsable API login
    path('api-auth/', include('rest_framework.urls')),
]