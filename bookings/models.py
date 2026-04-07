from django.db import models
from users.models import User
from equipment.models import Equipment

class Booking(models.Model):
    # Java: @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    id = models.BigAutoField(primary_key=True)

    # Java: @ManyToOne
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='bookings')

    # Java: String bookingType (HOURLY or DAILY)
    bookingType = models.CharField(max_length=10) 
    
    # Java: LocalDateTime
    startDateTime = models.DateTimeField()
    endDateTime = models.DateTimeField()
    
    # Java: Double totalAmount
    totalAmount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Java: String status (PENDING, APPROVED, PAID, CANCELLED)
    status = models.CharField(max_length=20, default='PENDING')

    class Meta:
        db_table = 'bookings'

    def __str__(self):
        return f"Booking {self.id} - {self.equipment.name} by {self.user.name}"