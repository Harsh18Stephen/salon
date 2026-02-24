from django.db import models
from django.utils import timezone


class Customer(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True)
    notes = models.TextField(blank=True, help_text="Internal notes about this customer")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.phone})"

    @property
    def total_visits(self):
        return self.appointments.filter(status='completed').count()

    @property
    def total_spent(self):
        from billing.models import Invoice
        return Invoice.objects.filter(
            appointment__customer=self,
            payment_status='paid'
        ).aggregate(
            total=models.Sum('amount')
        )['total'] or 0

    @property
    def last_visit(self):
        appt = self.appointments.filter(status='completed').order_by('-date').first()
        return appt.date if appt else None

    @classmethod
    def get_or_create_by_phone(cls, phone, name, email=''):
        customer, created = cls.objects.get_or_create(
            phone=phone,
            defaults={'name': name, 'email': email}
        )
        if not created and name:
            #Change name if  rebooks with a new name
            customer.name = name
            customer.save(update_fields=['name'])
        return customer, created
