from django.urls import path
from . import views

urlpatterns = [

    # FARMER / PUBLIC
    path('available/', views.get_available_equipment),
    path('<int:id>/', views.get_equipment_by_id),

    # VENDOR
    path('vendor/list/', views.get_vendor_equipment),
    path('vendor/<int:id>/', views.get_vendor_equipment_by_id),
    path('vendor/add/', views.add_equipment),
    path('vendor/update/<int:id>/', views.update_equipment),
    path('vendor/delete/<int:id>/', views.delete_equipment),
]
