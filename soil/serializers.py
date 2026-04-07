from rest_framework import serializers
from .models import SoilScan

class SoilScanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SoilScan
        fields = '__all__' # This includes all fields from your SoilScan model