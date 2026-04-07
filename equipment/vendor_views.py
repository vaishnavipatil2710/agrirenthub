from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from .services import EquipmentService
from .serializers import EquipmentSerializer

@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def upload_equipment(request, vendor_id):
    """
    ✅ POST: Create New Equipment
    Equivalent to Java: @PostMapping("/upload/{vendorId}")
    """
    try:
        # Java: MultipartFile file
        image_file = request.FILES.get('file')
        
        # Call service to save equipment and link vendor
        equipment = EquipmentService.save_equipment(
            data=request.data, 
            vendor_id=vendor_id, 
            image_file=image_file
        )
        
        # Return serialized data with absolute image URL
        serializer = EquipmentSerializer(equipment, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({"error": f"Upload failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["PUT"])
@parser_classes([MultiPartParser, FormParser])
def update_equipment(request, id):
    """
    ✅ PUT: Update Existing Equipment
    Equivalent to Java: @PutMapping("/upload/{id}")
    Fixes the 405 error from the frontend call.
    """
    try:
        # Java: if (file != null && !file.isEmpty())
        new_image = request.FILES.get('file')
        
        # Call service to handle field updates and image replacement
        updated_equipment = EquipmentService.update_equipment(
            equipment_id=id, 
            updated_data=request.data, 
            new_image=new_image
        )
        
        # Absolute URL context prevents broken images for different users
        serializer = EquipmentSerializer(updated_equipment, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({"error": f"Update failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["GET"])
def get_equipment_by_vendor(request, vendor_id):
    """
    ✅ GET: List Vendor Equipment
    Equivalent to Java: @GetMapping("/list/{vendorId}")
    """
    equipments = EquipmentService.get_equipment_by_vendor(vendor_id)
    serializer = EquipmentSerializer(equipments, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["DELETE"])
def delete_equipment(request, id):
    """
    ✅ DELETE: Remove Equipment
    Equivalent to Java: @DeleteMapping("/{id}")
    """
    try:
        EquipmentService.delete_equipment(id)
        return Response(status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)