from django.urls import path

from . import views
from .views_api import InternshipRequestDetailView, InternshipRequestListCreateView
from .views_apiview import InternshipRequestListAPIView

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),

    # Challenge A: Profile Page
    path('profile/', views.profile, name='profile'),

    # Challenge B: Registration Page
    path('register/', views.register, name='register'),

    # Challenge D: Internship Request Module
    path('requests/', views.my_requests, name='my_requests'),
    path('requests/new/', views.request_create, name='request_create'),
    path('requests/<int:pk>/review/', views.request_review,
         name='request_review'),

    # Lab 06: REST API (Generic Views)
    path('api/v1/internships/', InternshipRequestListCreateView.as_view(),
         name='internship-list-create'),
    path('api/v1/internships/<int:pk>/', InternshipRequestDetailView.as_view(),
         name='internship-detail'),

    # Lab 06 Part 3: the same list/create endpoint written with APIView
    path('api/v1/apiview/internships/', InternshipRequestListAPIView.as_view(),
         name='internship-apiview'),
]
