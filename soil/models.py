from django.db import models

# Create your models here.

from django.utils import timezone

class SoilScan(models.Model):
    # Java: username (track farmer)
    username = models.CharField(max_length=150)
    
    # Java: LocalDateTime scanDate (auto-set to now)
    scan_date = models.DateTimeField(default=timezone.now)
    
    # Java: imagePath (handle file uploads in Django)
    image = models.ImageField(upload_to='soil_scans/', null=True, blank=True)
    
    # ML Analysis Result Fields
    ph = models.FloatField(null=True, blank=True)
    moisture = models.IntegerField(null=True, blank=True)
    nitrogen = models.IntegerField(null=True, blank=True)
    phosphorus = models.IntegerField(null=True, blank=True)
    potassium = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = 'soil_scans'  # Matches your Java @Table name

    def __str__(self):
        return f"Scan {self.id} for {self.username}"
