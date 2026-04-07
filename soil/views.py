from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .services import SoilAnalysisService
from .serializers import SoilScanSerializer
from django.shortcuts import get_object_or_404
from .models import SoilScan

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def analyze_soil(request):
    """
    POST /api/soil/analyze
    Equivalent to analyzeSoil(@RequestParam MultipartFile soilImage, @RequestParam String username)
    """
    file = request.FILES.get('soilImage') # Matches frontend key 'soilImage'
    username = request.data.get('username')

    if not file or not username:
        return Response({"error": "Missing image or username"}, status=400)

    try:
        result = SoilAnalysisService.process_and_analyze(file, username)
        serializer = SoilScanSerializer(result)
        return Response(serializer.data, status=200)
    except Exception as e:
        return Response({"error": str(e)}, status=400)

@api_view(['GET'])
def get_report_by_id(request, pk):
    """
    GET /api/soil/report/{id}
    Equivalent to getReportById(@PathVariable Long id)
    """
    report = get_object_or_404(SoilScan, pk=pk)
    serializer = SoilScanSerializer(report)
    return Response(serializer.data)

@api_view(['POST'])
def link_report(request):
    """
    POST /api/soil/link-report
    Equivalent to linkReport(@RequestParam Long reportId, @RequestParam String mobile)
    """
    report_id = request.data.get('reportId')
    mobile = request.data.get('mobile')

    try:
        SoilAnalysisService.link_report_to_user(report_id, mobile)
        return Response(f"Report linked successfully to mobile: {mobile}", status=200)
    except Exception as e:
        return Response({"error": str(e)}, status=400)