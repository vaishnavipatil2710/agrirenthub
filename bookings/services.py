from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Booking
from users.models import User
from equipment.models import Equipment


class BookingService:
    """
    ✅ SAFE & PRODUCTION-READY BOOKING SERVICE
    """

    # --------------------------------------------------
    # CREATE BOOKING REQUEST
    # --------------------------------------------------
    @staticmethod
    @transaction.atomic
    def create_booking_request(user_id, equipment_id, request_data):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise ValidationError("User not found")

        try:
            equipment = Equipment.objects.get(id=equipment_id)
        except Equipment.DoesNotExist:
            raise ValidationError("Equipment not found")

        # 🚫 Self-booking protection
        if equipment.vendor_id == user_id:
            raise ValidationError("You cannot book your own equipment")

        # ❌ Block only if already approved booking exists
        if Booking.objects.filter(
            equipment=equipment,
            status="APPROVED"
        ).exists():
            raise ValidationError("Equipment already booked")

        booking = Booking.objects.create(
            user=user,
            equipment=equipment,
            bookingType=request_data.get("bookingType"),
            startDateTime=request_data.get("startDateTime"),
            endDateTime=request_data.get("endDateTime"),
            totalAmount=request_data.get("totalAmount"),
            status="PENDING"
        )

        return booking

    # --------------------------------------------------
    # APPROVE BOOKING (🔥 FIXED)
    # --------------------------------------------------
    @staticmethod
    @transaction.atomic
    def approve_booking(booking_id):
        try:
            booking = Booking.objects.select_for_update().get(id=booking_id)
        except Booking.DoesNotExist:
            raise ValidationError("Booking not found")

        # ✅ Only pending bookings allowed
        if booking.status != "PENDING":
            raise ValidationError("Only pending bookings can be approved")

        # ❌ Prevent double approval
        conflict = Booking.objects.filter(
            equipment=booking.equipment,
            status="APPROVED"
        ).exclude(id=booking_id).exists()

        if conflict:
            raise ValidationError("Equipment already approved for another booking")

        # ✅ Approve booking & lock equipment
        booking.status = "APPROVED"
        booking.equipment.available = False

        booking.equipment.save()
        booking.save()

    # --------------------------------------------------
    # PROCESS PAYMENT
    # --------------------------------------------------
    @staticmethod
    @transaction.atomic
    def process_payment(booking_id):
        try:
            booking = Booking.objects.get(id=booking_id)
        except Booking.DoesNotExist:
            raise ValidationError("Booking not found")

        if booking.status != "APPROVED":
            raise ValidationError("Only approved bookings can be paid")

        booking.status = "PAID"
        booking.save()

    # --------------------------------------------------
    # GET BOOKINGS
    # --------------------------------------------------
    @staticmethod
    def get_user_bookings(user_id):
        return Booking.objects.filter(user_id=user_id).order_by("-id")

    @staticmethod
    def get_vendor_bookings(vendor_id):
        return Booking.objects.filter(
            equipment__vendor_id=vendor_id
        ).order_by("-id")
