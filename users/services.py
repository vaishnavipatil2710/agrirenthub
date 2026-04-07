import os
import uuid
import requests
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError
from .models import SoilScan

class SoilAnalysisService:
    """
    ✅ CONVERTED SOIL ANALYSIS SERVICE
    Maps directly to logic from SoilAnalysisService.java
    """
    
    ML_API_URL = "http://localhost:5000/predict"

    @staticmethod
    def process_and_analyze(image_file, username):
        """
        ✅ Main Analysis Method
        Includes error checking for ML response and DB persistence.
        """
        # 1. Prepare for ML API call
        # We don't need to save the file locally first like Java; 
        # we can stream it directly to the ML API.
        files = {'file': (image_file.name, image_file.read(), image_file.content_type)}
        
        try:
            # 2. Call Python ML API (Replacing RestTemplate)
            response = requests.post(SoilAnalysisService.ML_API_URL, files=files)
            response.raise_for_status()
            ml_result = response.json()
        except requests.exceptions.RequestException as e:
            raise ValidationError(f"ML API Connection Error: {str(e)}")

        if not ml_result:
            raise ValidationError("ML API failed to return results")

        # 🛑 Check for Error Status from Python (Crops/Sky Detection)
        if ml_result.get("status") == "error":
            raise ValidationError(ml_result.get("message", "Invalid soil image"))

        # 3. Build and Save the SoilScan object
        # Django's .create() handles saving the file to the 'upload_to' path automatically
        scan = SoilScan.objects.create(
            username=username,
            image=image_file,  # Django handles the storage logic here
            ph=float(ml_result.get("ph", 0)),
            moisture=int(ml_result.get("moisture", 0)),
            nitrogen=int(ml_result.get("nitrogen", 0)),
            phosphorus=int(ml_result.get("phosphorus", 0)),
            potassium=int(ml_result.get("potassium", 0))
        )

        return scan

    @staticmethod
    def link_report_to_user(report_id, mobile):
        """Logic: Link guest report to a registered mobile number"""
        try:
            scan = SoilScan.objects.get(id=report_id)
            scan.username = mobile
            scan.save()
            return scan
        except SoilScan.DoesNotExist:
            raise ValidationError(f"Soil report not found with ID: {report_id}")

    @staticmethod
    def get_scan_by_id(report_id):
        """Logic: Fetch single scan by ID"""
        try:
            return SoilScan.objects.get(id=report_id)
        except SoilScan.DoesNotExist:
            raise ValidationError(f"Report not found with ID: {report_id}")