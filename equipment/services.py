import os
from pathlib import Path
from django.core.exceptions import ValidationError
from .models import Equipment
from users.models import User

class EquipmentService:
    """
    ✅ CONVERTED EQUIPMENT SERVICE
    Directly maps logic from EquipmentService.java
    """

    @staticmethod
    def get_equipment_by_id(equipment_id):
        """Logic: findById(id).orElseThrow(...)"""
        try:
            return Equipment.objects.get(id=equipment_id)
        except Equipment.DoesNotExist:
            raise ValidationError(f"Equipment not found with ID: {equipment_id}")

    @staticmethod
    def get_available_equipment():
        """Logic: findByAvailableTrue()"""
        return Equipment.objects.filter(available=True)

    @staticmethod
    def get_equipment_by_vendor(vendor_id):
        """Logic: findByVendorId(vendorId)"""
        return Equipment.objects.filter(vendor_id=vendor_id)

    @staticmethod
    def save_equipment(data, vendor_id, image_file=None):
        """Logic: Linked to Vendor and ensures Image is present"""
        try:
            vendor = User.objects.get(id=vendor_id)
        except User.DoesNotExist:
            raise ValidationError(f"Vendor not found with ID: {vendor_id}")

        # Java: if (imageUrl == null || imageUrl.isBlank())
        if not image_file:
            raise ValidationError("Real-time image path is required for listing.")

        return Equipment.objects.create(
            vendor=vendor,
            name=data.get("name"),
            description=data.get("description"),
            pricePerDay=data.get("pricePerDay"),
            pricePerHour=data.get("pricePerHour", 0),
            quantity=data.get("quantity", 1),
            image=image_file,
            available=True # Default to available on add
        )

    @staticmethod
    def update_equipment(equipment_id, updated_data, new_image=None):
        """Logic: Handles field updates without losing image path"""
        equipment = EquipmentService.get_equipment_by_id(equipment_id)

        equipment.name = updated_data.get("name", equipment.name)
        equipment.description = updated_data.get("description", equipment.description)
        equipment.pricePerDay = updated_data.get("pricePerDay", equipment.pricePerDay)
        equipment.quantity = updated_data.get("quantity", equipment.quantity)

        # Only update image if a new local upload path is provided
        if new_image:
            equipment.image = new_image

        equipment.save()
        return equipment

    @staticmethod
    def delete_equipment(equipment_id):
        """Logic: Database record + Physical File Cleanup"""
        equipment = EquipmentService.get_equipment_by_id(equipment_id)
        
        # Java physical file cleanup logic
        if equipment.image:
            try:
                # os.path.exists check equivalent to Java File.exists()
                if os.path.isfile(equipment.image.path):
                    os.remove(equipment.image.path)
                    print(f"Physical file deleted: {equipment.image.name}")
            except Exception as e:
                # Log error but continue to delete DB record as per Java logic
                print(f"Cleanup Error (File might be in use): {str(e)}")

        equipment.delete()