from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    """
    ✅ Full Booking Serializer with proper camelCase → snake_case mapping
    """

    # ----------------------------
    # USER & EQUIPMENT INFO
    # ----------------------------
    user_name = serializers.ReadOnlyField(source='user.name')
    equipment_name = serializers.ReadOnlyField(source='equipment.name')
    vendor_id = serializers.ReadOnlyField(source='equipment.vendor.id')

    # ----------------------------
    # BOOKING FIELD MAPPINGS
    # ----------------------------
    booking_type = serializers.CharField(source='bookingType')
    start_date_time = serializers.DateTimeField(source='startDateTime')
    end_date_time = serializers.DateTimeField(source='endDateTime')
    total_amount = serializers.DecimalField(
        source='totalAmount',
        max_digits=10,
        decimal_places=2
    )

    # ----------------------------
    # EQUIPMENT IMAGE
    # ----------------------------
    equipment_image = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            'id',
            'user',
            'user_name',
            'equipment',
            'equipment_name',
            'vendor_id',
            'equipment_image',
            'booking_type',
            'start_date_time',
            'end_date_time',
            'total_amount',
            'status'
        ]
        read_only_fields = ['id', 'status']

    def get_equipment_image(self, obj):
        if obj.equipment and obj.equipment.image:
            return obj.equipment.image.url
        return None
