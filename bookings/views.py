from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

import razorpay

from .services import BookingService
from .serializers import BookingSerializer
from .models import Booking


# --------------------------------------------------
# RAZORPAY CLIENT
# --------------------------------------------------
razorpay_client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)


# --------------------------------------------------
# CREATE BOOKING REQUEST
# --------------------------------------------------
@csrf_exempt
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def request_booking(request):
    try:
        user_id = request.query_params.get("userId")
        equipment_id = request.query_params.get("equipmentId")

        if not user_id or not equipment_id:
            return Response(
                {"error": "userId or equipmentId missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking = BookingService.create_booking_request(
            user_id,
            equipment_id,
            request.data
        )

        serializer = BookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# --------------------------------------------------
# GET USER BOOKINGS
# --------------------------------------------------
@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def get_user_bookings(request, user_id):
    try:
        bookings = BookingService.get_user_bookings(user_id)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)


# --------------------------------------------------
# GET VENDOR BOOKINGS
# --------------------------------------------------
@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def get_vendor_bookings(request, vendor_id):
    try:
        bookings = BookingService.get_vendor_bookings(vendor_id)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)


# --------------------------------------------------
# APPROVE BOOKING (VENDOR)
# --------------------------------------------------
@csrf_exempt
@api_view(["PUT"])
@authentication_classes([])
@permission_classes([AllowAny])
def approve_booking(request, id):
    try:
        BookingService.approve_booking(id)
        return Response(
            {"message": "Booking approved successfully"},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


# --------------------------------------------------
# CREATE RAZORPAY PAYMENT ORDER (USER)
# --------------------------------------------------
@csrf_exempt
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def create_payment_order(request, id):
    try:
        booking = Booking.objects.get(id=id)

        # 🔒 Security check
        if booking.status != "APPROVED":
            return Response(
                {"error": "Booking must be approved before payment"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Convert rupees → paise
        amount_paise = int(float(booking.totalAmount) * 100)

        order = razorpay_client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1
        })

        return Response({
            "order_id": order["id"],
            "amount": amount_paise,
            "currency": "INR",
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "booking_id": booking.id
        }, status=status.HTTP_200_OK)

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


# --------------------------------------------------
# VERIFY RAZORPAY PAYMENT & MARK BOOKING AS PAID
# --------------------------------------------------
@csrf_exempt
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def verify_payment(request, id):
    try:
        booking = Booking.objects.get(id=id)

        data = request.data

        params = {
            "razorpay_order_id": data.get("razorpay_order_id"),
            "razorpay_payment_id": data.get("razorpay_payment_id"),
            "razorpay_signature": data.get("razorpay_signature"),
        }

        # 🔐 Verify Razorpay signature
        razorpay_client.utility.verify_payment_signature(params)

        # ✅ Mark booking as PAID
        booking.status = "PAID"
        booking.save()

        return Response(
            {"message": "Payment verified & booking marked as PAID"},
            status=status.HTTP_200_OK
        )

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    except razorpay.errors.SignatureVerificationError:
        return Response(
            {"error": "Payment verification failed"},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


# --------------------------------------------------
# BACKUP / LEGACY PAYMENT PROCESS
# --------------------------------------------------
@csrf_exempt
@api_view(["PUT"])
@authentication_classes([])
@permission_classes([AllowAny])
def process_payment(request, id):
    try:
        BookingService.process_payment(id)
        return Response(
            {"message": "Payment processed (legacy)"},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
