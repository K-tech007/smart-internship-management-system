from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views
from .views_api import (
    InternshipRequestViewSet,
    InternshipRequestListCreateView,
    InternshipRequestDetailView,
)
from .views_apiview import InternshipRequestListAPIView


# Lab 07: ViewSet Router
router = DefaultRouter()

router.register(
    r'internships',
    InternshipRequestViewSet,
    basename='internship-viewset',
)


urlpatterns = [
    # Authentication and Dashboard
    path('', views.dashboard, name='home'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),

    # Profile and Registration
    path('profile/', views.profile, name='profile'),
    path('register/', views.register, name='register'),

    # Internship Request Module
    path('requests/', views.my_requests, name='my_requests'),
    path('requests/new/', views.request_create, name='request_create'),
    path(
        'requests/<int:pk>/review/',
        views.request_review,
        name='request_review',
    ),

    # Lab 06: Generic Views
    path(
        'api/v1/internships/',
        InternshipRequestListCreateView.as_view(),
        name='internship-list-create',
    ),
    path(
        'api/v1/internships/<int:pk>/',
        InternshipRequestDetailView.as_view(),
        name='internship-detail',
    ),

    # Lab 06: APIView
    path(
        'api/v1/apiview/internships/',
        InternshipRequestListAPIView.as_view(),
        name='internship-apiview',
    ),

    # Lab 07: ModelViewSet and Router
    path('api/v1/viewset/', include(router.urls)),
]