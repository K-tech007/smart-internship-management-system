from django.urls import path

from . import views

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
]
