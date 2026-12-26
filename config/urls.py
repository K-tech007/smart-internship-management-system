
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Existing website
    path('', include('accounts.urls')),

    # Internship REST API
    path('', include('internships.urls')),
]
