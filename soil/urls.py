from django.urls import path
from . import views

urlpatterns = [
    path('analyze/', views.analyze_soil, name='soil_analyze'),
    path('report/<int:pk>/', views.get_report_by_id, name='soil_report'),
    path('link-report/', views.link_report, name='soil_link'),
]