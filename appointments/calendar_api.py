from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Appointment


@login_required
def calendar_api(request):
    """GET /admin/appointments/calendar/events/?start=...&end=... """

    start = request.GET.get('start')
    end = request.GET.get('end')

    qs = Appointment.objects.select_related('customer', 'service').exclude(
        status__in=[Appointment.Status.CANCELLED, Appointment.Status.NO_SHOW]
    )

    if start:
        qs = qs.filter(date__gte=start[:10])  
    if end:
        qs = qs.filter(date__lte=end[:10])

    STATUS_COLORS = {
        'booked':    '#1a73e8',
        'confirmed': '#2d8653',
        'completed': '#5a5a7a',
        'no_show':   '#e67e22',
    }

    events = []
    for appt in qs:
        events.append({
            'id': appt.pk,
            'title': f"{appt.customer.name} — {appt.service.name}",
            'start': f"{appt.date}T{appt.start_time}",
            'end':   f"{appt.date}T{appt.end_time}",
            'color': STATUS_COLORS.get(appt.status, '#c9a96e'),
            'url':   f"/admin/appointments/{appt.pk}/",
            'extendedProps': {
                'customer': appt.customer.name,
                'service':  appt.service.name,
                'status':   appt.get_status_display(),
                'phone':    appt.customer.phone,
            }
        })

    return JsonResponse(events, safe=False)
