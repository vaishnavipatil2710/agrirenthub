from rest_framework import serializers
from .models import Equipment


class EquipmentSerializer(serializers.ModelSerializer):
    # Vendor info (read-only)
    vendor_id = serializers.ReadOnlyField(source="vendor.id")
    vendor_name = serializers.ReadOnlyField(source="vendor.name")

    # Image URL for frontend display
    imageUrl = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Equipment
        fields = [
            "id",
            "name",
            "description",

            # ✅ MODEL FIELDS (camelCase)
            "pricePerDay",
            "pricePerHour",
            "quantity",
            "available",
            "image",

            # extra
            "imageUrl",
            "vendor_id",
            "vendor_name",
        ]

        extra_kwargs = {
            "image": {"write_only": True}
        }

    def get_imageUrl(self, obj):
        if obj.image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
