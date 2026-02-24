from django.db import models
from django.utils import timezone
from appointments.models import Appointment


class Invoice(models.Model):

    class PaymentMode(models.TextChoices):
        CASH = 'cash', 'Cash'
        UPI = 'upi', 'UPI'
        CARD = 'card', 'Card'
        ONLINE = 'online', 'Online'

    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'

    class PaymentTiming(models.TextChoices):
        PREPAID = 'prepaid', 'Prepaid'        
        PAY_AT_SALON = 'pay_at_salon', 'Pay at Salon'

    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.PROTECT,
        related_name='invoice'
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    discount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    payment_mode = models.CharField(
        max_length=20,
        choices=PaymentMode.choices,
        blank=True
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    payment_timing = models.CharField(
        max_length=20,
        choices=PaymentTiming.choices,
        default=PaymentTiming.PAY_AT_SALON
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"INV-{self.pk:04d} | {self.appointment.customer.name} | ₹{self.final_amount}"

    @property
    def final_amount(self):
        return self.amount - self.discount

    def mark_paid(self, mode: str):
        self.payment_status = self.PaymentStatus.PAID
        self.payment_mode = mode
        self.paid_at = timezone.now()
        self.save(update_fields=['payment_status', 'payment_mode', 'paid_at'])

    @classmethod
    def create_for_appointment(cls, appointment: Appointment, timing: str = 'pay_at_salon'):
        #called from booking aftter appointment 
        return cls.objects.create(
            appointment=appointment,
            amount=appointment.service.price,
            payment_timing=timing,
            payment_status=cls.PaymentStatus.PENDING,
        )
