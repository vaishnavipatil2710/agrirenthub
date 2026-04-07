from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin
)
from django.utils import timezone


class UserManager(BaseUserManager):

    def create_user(
        self,
        mobile,
        aadhaar,
        name,
        role,
        address="",
        password=None,
        **extra_fields
    ):
        if not mobile:
            raise ValueError("Users must have a mobile number")

        user = self.model(
            mobile=mobile,
            aadhaar=aadhaar,
            name=name,
            role=role,
            address=address,
            **extra_fields
        )

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        mobile,
        aadhaar,
        name,
        role="FARMER",
        address="",
        password=None,
        **extra_fields
    ):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(
            mobile=mobile,
            aadhaar=aadhaar,
            name=name,
            role=role,
            address=address,
            password=password,
            **extra_fields
        )


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ("FARMER", "Farmer"),
        ("VENDOR", "Vendor"),
    )

    name = models.CharField(max_length=100)
    address = models.TextField(blank=True)
    mobile = models.CharField(max_length=10, unique=True)
    aadhaar = models.CharField(max_length=12, unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    # 🔐 Admin-required fields
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    # 🕒 Dates
    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)  # 🔥 FIXED

    objects = UserManager()

    USERNAME_FIELD = "mobile"
    REQUIRED_FIELDS = ["aadhaar", "name", "role"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.name} ({self.role})"
