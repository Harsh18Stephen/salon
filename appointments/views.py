import json
from datetime import datetime, date
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET, require_POST
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from services.models import Service
from customers.models import Customer
from billing.models import Invoice
from .models import Appointment, SlotEngine
from .forms import BookingForm, AppointmentStatusForm


def booking_view(request):    
    #GET: form.
    #POST: validate, create customer, create appointment, create invoice.
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                #create customer
                customer, _ = Customer.get_or_create_by_phone(
                    phone=form.cleaned_data['phone'],
                    name=form.cleaned_data['name'],
                    email=form.cleaned_data.get('email', ''),
                )

                #create appointment
                appointment = Appointment.objects.create(
                    customer=customer,
                    service=form.cleaned_data['service'],
                    date=form.cleaned_data['date'],
                    start_time=form.cleaned_data['start_time_obj'],
                    notes=form.cleaned_data.get('notes', ''),
                )

                timing = form.cleaned_data['payment_mode']
                invoice = Invoice.create_for_appointment(appointment, timing=timing)

                #razor pay integration
                if timing == 'prepaid':
                    invoice.mark_paid(mode='online')

                request.session['last_booking_id'] = appointment.pk

            return redirect('booking_success')
    else:
        form = BookingForm()

    services = Service.objects.filter(is_active=True)
    return render(request, 'appointments/book.html', {
        'form': form,
        'services': services,
    })


def booking_success_view(request):
    booking_id = request.session.pop('last_booking_id', None)
    appointment = None
    if booking_id:
        appointment = Appointment.objects.select_related(
            'customer', 'service'
        ).filter(pk=booking_id).first()
    return render(request, 'appointments/booking_success.html', {
        'appointment': appointment
    })


@require_GET
def available_slots_api(request):
    #AJAX endpoint GET /book/slots/?date=YYYY-MM-DD&service=<id>, return JSOn list of time slots 
    date_str = request.GET.get('date')
    service_id = request.GET.get('service')

    if not date_str or not service_id:
        return JsonResponse({'error': 'date and service are required'}, status=400)

    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'Invalid date format'}, status=400)

    if target_date < date.today():
        return JsonResponse({'slots': [], 'message': 'Cannot book past dates'})

    try:
        service = Service.objects.get(pk=service_id, is_active=True)
    except Service.DoesNotExist:
        return JsonResponse({'error': 'Service not found'}, status=404)

    engine = SlotEngine(target_date=target_date, service=service)
    slots = engine.get_available_slots()

    return JsonResponse({
        'slots': slots,
        'service_name': service.name,
        'duration': service.duration_minutes,
        'date': date_str,
    })


#admin 

@login_required
def dashboard_view(request):
    today = timezone.localdate()
    todays_appointments = Appointment.objects.filter(
        date=today
    ).select_related('customer', 'service').order_by('start_time')

    stats = {
        'total': todays_appointments.count(),
        'booked': todays_appointments.filter(status='booked').count(),
        'completed': todays_appointments.filter(status='completed').count(),
        'cancelled': todays_appointments.filter(status='cancelled').count(),
    }

    return render(request, 'appointments/dashboard.html', {
        'appointments': todays_appointments,
        'stats': stats,
        'today': today,
    })


@login_required
def calendar_view(request):
    return render(request, 'appointments/calendar.html')


@login_required
def appointment_list_view(request):
    filter_date = request.GET.get('date')
    filter_status = request.GET.get('status')

    qs = Appointment.objects.select_related('customer', 'service').order_by('-date', 'start_time')

    if filter_date:
        try:
            qs = qs.filter(date=datetime.strptime(filter_date, '%Y-%m-%d').date())
        except ValueError:
            pass

    if filter_status:
        qs = qs.filter(status=filter_status)

    return render(request, 'appointments/appointment_list.html', {
        'appointments': qs,
        'statuses': Appointment.Status.choices,
        'filter_date': filter_date,
        'filter_status': filter_status,
    })


@login_required
def appointment_detail_view(request, pk):
    appointment = get_object_or_404(
        Appointment.objects.select_related('customer', 'service'),
        pk=pk
    )
    invoice = getattr(appointment, 'invoice', None)

    if request.method == 'POST':
        form = AppointmentStatusForm(request.POST, instance=appointment)
        if form.is_valid():
            updated = form.save()

            # If marked completed and no invoice yet, auto-create one
            if updated.status == Appointment.Status.COMPLETED and not invoice:
                Invoice.create_for_appointment(updated, timing='pay_at_salon')
                messages.success(request, "Appointment completed. Invoice created.")
            else:
                messages.success(request, "Appointment updated.")

            return redirect('appointment_detail', pk=pk)
    else:
        form = AppointmentStatusForm(instance=appointment)

    return render(request, 'appointments/appointment_detail.html', {
        'appointment': appointment,
        'invoice': invoice,
        'form': form,
    })
