from django.db import models
from users.models import User

class Equipment(models.Model):
    # Java: @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    id = models.BigAutoField(primary_key=True)

    name = models.CharField(max_length=255)
    description = models.TextField()

    # Java: double pricePerDay, double pricePerHour, int quantity
    pricePerDay = models.DecimalField(max_digits=10, decimal_places=2)
    pricePerHour = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    quantity = models.IntegerField(default=1)

    # Java: @Lob String imageUrl (Handled as a file in Python for better performance)
    image = models.ImageField(upload_to='equipment/', null=False)

    # Java: boolean available
    available = models.BooleanField(default=True)

    # Java: @ManyToOne @JoinColumn(name = "vendor_id")
    vendor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='equipments')

    class Meta:
        db_table = 'equipment'

    def __str__(self):
        return self.name