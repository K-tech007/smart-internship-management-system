
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    StudentProfileViewSet,
    InternshipRequestViewSet
)

router = DefaultRouter()

router.register(
    r'students',
    StudentProfileViewSet,
    basename='student'
)

router.register(
    r'requests',
    InternshipRequestViewSet,
    basename='internship-request'
)

urlpatterns = [
    path('api/v1/', include(router.urls)),
]

