from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta
from .models import Appointment


@require_POST
def cancel_appointment_view(request, pk):

    appointment = get_object_or_404(Appointment, pk=pk)
    is_admin = request.user.is_authenticated

    if not appointment.is_cancellable:
        messages.error(request, "This appointment cannot be cancelled.")
        _redirect_back(request, appointment, is_admin)

    # 2-hour  check
    appt_start_dt = datetime.combine(appointment.date, appointment.start_time)
    
    appt_start_dt = timezone.make_aware(appt_start_dt)
    now = timezone.now()
    time_until = appt_start_dt - now

    if not is_admin and time_until < timedelta(hours=2):
        messages.error(
            request,
            f"Appointments cannot be cancelled within 2 hours of the start time. "
            f"Please call us directly."
        )
        return redirect('booking_success')  

    appointment.status = Appointment.Status.CANCELLED
    appointment.save(update_fields=['status', 'updated_at'])

    # razorpay yet to install, note:- refund processing
    invoice = getattr(appointment, 'invoice', None)
    if invoice and invoice.payment_status == 'paid':
        invoice.notes = f"[REFUND REQUIRED] Appointment cancelled by {'staff' if is_admin else 'customer'}."
        invoice.save(update_fields=['notes'])

    if is_admin:
        messages.success(request, f"Appointment for {appointment.customer.name} has been cancelled.")
        return redirect('appointment_detail', pk=pk)
    else:
        messages.success(request, "Your appointment has been cancelled successfully.")
        return redirect('home')


def _redirect_back(request, appointment, is_admin):
    if is_admin:
        return redirect('appointment_detail', pk=appointment.pk)
    return redirect('home')
