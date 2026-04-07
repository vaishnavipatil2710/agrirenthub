from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("mobile",)
    list_display = ("mobile", "name", "role", "is_staff", "is_active")
    search_fields = ("mobile", "name", "aadhaar")
    list_filter = ("role", "is_staff", "is_active")

    fieldsets = (
        (None, {"fields": ("mobile", "password")}),
        ("Personal Info", {"fields": ("name", "aadhaar", "address", "role")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("mobile", "name", "aadhaar", "role", "address", "password1", "password2"),
        }),
    )

    filter_horizontal = ("groups", "user_permissions")
