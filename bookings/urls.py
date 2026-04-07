from django.urls import path
from . import views

urlpatterns = [

    # -----------------------------
    # BOOKING CORE APIs
    # -----------------------------
    path('request', views.request_booking, name='request_booking'),
    path('confirm/<int:id>/', views.approve_booking, name='approve_booking'),

    # -----------------------------
    # BOOKINGS FETCH
    # -----------------------------
    path('user/<int:user_id>/', views.get_user_bookings, name='user_bookings'),
    path('vendor/<int:vendor_id>/', views.get_vendor_bookings, name='vendor_bookings'),

    # -----------------------------
    # 💳 PAYMENT GATEWAY (RAZORPAY)
    # -----------------------------
    path('pay/create/<int:id>/', views.create_payment_order, name='create_payment_order'),
    path('pay/verify/<int:id>/', views.verify_payment, name='verify_payment'),

    # -----------------------------
    # OPTIONAL / BACKUP PAYMENT
    # -----------------------------
    path('pay/<int:id>/', views.process_payment, name='process_payment'),
]
