from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Equipment
from .serializers import EquipmentSerializer

# ✅ FIX: Booking belongs to bookings app, NOT equipment
from bookings.models import Booking


# --------------------------------------------------
# GET AVAILABLE EQUIPMENT (FARMER DASHBOARD)
# URL: /api/equipment/available/
# --------------------------------------------------
@api_view(["GET"])
@permission_classes([AllowAny])
def get_available_equipment(request):
    """
    Get all available equipment (Farmer dashboard)
    """
    equipments = Equipment.objects.filter(available=True)

    serializer = EquipmentSerializer(
        equipments,
        many=True,
        context={"request": request}
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


# --------------------------------------------------
# GET EQUIPMENT BY ID (PUBLIC – BOOKING PAGE)
# URL: /api/equipment/<id>/
# --------------------------------------------------
@api_view(["GET"])
@permission_classes([AllowAny])
def get_equipment_by_id(request, id):
    """
    Public GET for booking page
    """
    try:
        equipment = Equipment.objects.get(id=id)
    except Equipment.DoesNotExist:
        return Response(
            {"error": "Equipment not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = EquipmentSerializer(
        equipment,
        context={"request": request}
    )
    return Response(serializer.data, status=status.HTTP_200_OK)


# --------------------------------------------------
# GET ALL EQUIPMENT FOR LOGGED-IN VENDOR
# URL: /api/equipment/vendor/list/
# --------------------------------------------------
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_vendor_equipment(request):
    """
    Get all equipment for logged-in vendor
    """
    user = request.user

    if user.role != "VENDOR":
        return Response(
            {"error": "Only vendors can access this resource"},
            status=status.HTTP_403_FORBIDDEN
        )

    equipments = Equipment.objects.filter(vendor=user)

    serializer = EquipmentSerializer(
        equipments,
        many=True,
        context={"request": request}
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


# --------------------------------------------------
# GET SINGLE EQUIPMENT (VENDOR – EDIT PAGE)
# URL: /api/equipment/vendor/<id>/
# --------------------------------------------------
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_vendor_equipment_by_id(request, id):
    """
    Vendor-only GET for edit page
    """
    user = request.user

    try:
        equipment = Equipment.objects.get(id=id, vendor=user)
    except Equipment.DoesNotExist:
        return Response(
            {"error": "Equipment not found or access denied"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = EquipmentSerializer(
        equipment,
        context={"request": request}
    )
    return Response(serializer.data, status=status.HTTP_200_OK)


# --------------------------------------------------
# ADD EQUIPMENT (VENDOR ONLY)
# URL: /api/equipment/vendor/add/
# --------------------------------------------------
@api_view(["POST"])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def add_equipment(request):
    """
    Add new equipment (Vendor only)
    """
    user = request.user

    if user.role != "VENDOR":
        return Response(
            {"error": "Only vendors can add equipment"},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = EquipmentSerializer(
        data=request.data,
        context={"request": request}
    )

    if serializer.is_valid():
        serializer.save(vendor=user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --------------------------------------------------
# UPDATE EQUIPMENT (VENDOR ONLY)
# URL: /api/equipment/vendor/update/<id>/
# --------------------------------------------------
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_equipment(request, id):
    """
    Update equipment (Vendor only)
    """
    user = request.user

    try:
        equipment = Equipment.objects.get(id=id, vendor=user)
    except Equipment.DoesNotExist:
        return Response(
            {"error": "Equipment not found or access denied"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = EquipmentSerializer(
        equipment,
        data=request.data,
        partial=True,
        context={"request": request}
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --------------------------------------------------
# DELETE EQUIPMENT (VENDOR ONLY)
# URL: /api/equipment/vendor/delete/<id>/
# --------------------------------------------------
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_equipment(request, id):
    """
    Delete equipment (Vendor only)
    """
    user = request.user

    try:
        equipment = Equipment.objects.get(id=id, vendor=user)
        equipment.delete()
        return Response(
            {"message": "Equipment deleted successfully"},
            status=status.HTTP_200_OK
        )

    except Equipment.DoesNotExist:
        return Response(
            {"error": "Equipment not found or access denied"},
            status=status.HTTP_404_NOT_FOUND
        )
