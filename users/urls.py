from django.urls import path
from . import views

urlpatterns = [
    path('csrf/', views.csrf),
    path('register/', views.register),
    path('login/', views.user_login),
    path('logout/', views.user_logout),
    path('auth-status/', views.auth_status),
]
