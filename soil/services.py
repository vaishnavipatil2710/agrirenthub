import os
import requests
import uuid
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from .models import SoilScan

class SoilAnalysisService:
    ML_API_URL = "http://localhost:5000/predict"
    
    @staticmethod
    def process_and_analyze(file, username):
        # 1. Save the file locally (Django handles directories automatically)
        fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'soil_scans'))
        filename = f"{uuid.uuid4()}_{file.name}"
        saved_name = fs.save(filename, file)
        file_url = fs.path(saved_name)

        # 2. Prepare request for Python ML API (Equivalent to MultiValueMap)
        try:
            # We open the file in binary mode to send it
            with fs.open(saved_name, 'rb') as f:
                files = {'file': (file.name, f, file.content_type)}
                
                # 3. Call Python API (Equivalent to restTemplate.postForEntity)
                response = requests.post(SoilAnalysisService.ML_API_URL, files=files)
                
            if response.status_code != 200:
                raise Exception("ML API failed to return results")

            ml_result = response.json()

            # 🛑 Check for Error Status (Crops/Sky Detection)
            if ml_result.get("status") == "error":
                # Delete the uploaded file if it's not actually soil
                fs.delete(saved_name)
                raise Exception(ml_result.get("message"))

            # 4. Build and Save the SoilScan object
            scan = SoilScan.objects.create(
                username=username,
                image=f"soil_scans/{saved_name}", # Relative path for ImageField
                ph=float(ml_result.get("ph")),
                moisture=int(ml_result.get("moisture")),
                nitrogen=int(ml_result.get("nitrogen")),
                phosphorus=int(ml_result.get("phosphorus")),
                potassium=int(ml_result.get("potassium"))
            )
            return scan

        except requests.exceptions.RequestException as e:
            raise Exception(f"Connection to ML Service failed: {str(e)}")

    @staticmethod
    def link_report_to_user(report_id, mobile):
        """Equivalent to linkReportToUser"""
        try:
            scan = SoilScan.objects.get(id=report_id)
            scan.username = mobile
            scan.save()
            return scan
        except SoilScan.DoesNotExist:
            raise Exception(f"Soil report not found with ID: {report_id}")