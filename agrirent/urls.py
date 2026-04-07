from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


# --------------------------------------------------
# FRONTEND VIEWS (PUBLIC)
# --------------------------------------------------

def index_view(request):
    return render(request, 'index.html')

def public_menu_view(request):
    return render(request, 'dashboard.html')

def register_view(request):
    return render(request, 'register.html')

def login_view(request):
    return render(request, 'login.html')


# --------------------------------------------------
# PROTECTED VIEWS (AUTH REQUIRED)
# --------------------------------------------------

@login_required(login_url='login')
def user_dashboard_view(request):
    return render(request, 'user-dashboard.html')

@login_required(login_url='login')
def vendor_dashboard_view(request):
    return render(request, 'vendor-dashboard.html')

@login_required(login_url='login')
def manage_equipment_view(request):
    return render(request, 'manage-equipment.html')

@login_required(login_url='login')
def vendor_add_equipment_view(request):
    return render(request, 'vendor-add-equipment.html')

@login_required(login_url='login')
def vendor_bookings_view(request):
    return render(request, 'vendor-bookings.html')

@login_required(login_url='login')
def user_bookings_view(request):
    return render(request, 'user-bookings.html')

@login_required(login_url='login')
def booking_page_view(request):
    return render(request, 'booking.html')

@login_required(login_url='login')
def edit_equipment_view(request, equipment_id=None):
    return render(request, 'edit-equipment.html')


# --------------------------------------------------
# PUBLIC PAGES
# --------------------------------------------------

def soil_analysis_view(request):
    return render(request, 'soil-analysis.html')

def report_view(request):
    return render(request, 'report-view.html')


# --------------------------------------------------
# SMART ROLE-BASED REDIRECT (FIXED)
# --------------------------------------------------

@login_required(login_url='login')
def smart_redirect_view(request):
    """
    Redirect user based on role after login
    """
    role = getattr(request.user, 'role', None)

    if role == 'VENDOR':
        return redirect('vendor_dashboard')
    elif role == 'FARMER':
        return redirect('user_dashboard')

    return redirect('login')


# --------------------------------------------------
# URL PATTERNS
# --------------------------------------------------

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API Routes
    path('api/users/', include('users.urls')),
    path('api/equipment/', include('equipment.urls')),
    path('api/bookings/', include('bookings.urls')),
    path('api/soil/', include('soil.urls')),

    # Public Pages
    path('', index_view, name='home'),
    path('dashboard/', public_menu_view, name='public_dashboard'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('auth-check/', smart_redirect_view, name='auth_check'),

    # User Pages
    path('user-dashboard/', user_dashboard_view, name='user_dashboard'),
    path('user-bookings/', user_bookings_view, name='user_bookings'),
    path('booking/', booking_page_view, name='booking_page'),

    # Vendor Pages
    path('vendor-dashboard/', vendor_dashboard_view, name='vendor_dashboard'),
    path('manage-equipment/', manage_equipment_view, name='manage_equipment'),
    path('vendor-bookings/', vendor_bookings_view, name='vendor_bookings'),
    path('add-equipment/', vendor_add_equipment_view, name='add_equipment'),

    # Other Pages
    path('soil-analysis/', soil_analysis_view, name='soil_analysis'),
    path('report-view/', report_view, name='report_view'),

    # Equipment Edit
    path('edit-equipment/<int:equipment_id>/', edit_equipment_view, name='edit_equipment'),
]


# --------------------------------------------------
# MEDIA FILES (LOCAL DEV ONLY)
# --------------------------------------------------
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
