from django.contrib import admin
from services.models import Service
from customers.models import Customer
from appointments.models import Appointment
from billing.models import Invoice


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration_minutes', 'price', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']
    list_editable = ['is_active', 'price']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email', 'created_at']
    search_fields = ['name', 'phone']
    readonly_fields = ['created_at']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['customer', 'service', 'date', 'start_time', 'end_time', 'status']
    list_filter = ['status', 'date']
    search_fields = ['customer__name', 'customer__phone', 'service__name']
    readonly_fields = ['end_time', 'created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'final_amount', 'payment_status', 'payment_mode', 'paid_at']
    list_filter = ['payment_status', 'payment_mode', 'payment_timing']
    readonly_fields = ['created_at', 'paid_at']
