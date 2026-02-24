from django.db import models
from django.utils import timezone
from django.conf import settings
from datetime import datetime, timedelta, date, time
from services.models import Service
from customers.models import Customer


class Appointment(models.Model):

    class Status(models.TextChoices):
        BOOKED = 'booked', 'Booked'
        CONFIRMED = 'confirmed', 'Confirmed'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'
        NO_SHOW = 'no_show', 'No Show'

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='appointments'
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='appointments'
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.BOOKED
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date', 'start_time']
        # Prevent overlapping 
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_time__gt=models.F('start_time')),
                name='end_time_after_start_time'
            )
        ]

    def __str__(self):
        return f"{self.customer.name} — {self.service.name} on {self.date} at {self.start_time.strftime('%I:%M %p')}"

    def save(self, *args, **kwargs):
        if self.start_time and self.service_id:
            start_dt = datetime.combine(date.today(), self.start_time)
            end_dt = start_dt + timedelta(minutes=self.service.duration_minutes)
            self.end_time = end_dt.time()
        super().save(*args, **kwargs)

    @property
    def duration_display(self):
        return self.service.formatted_duration

    @property
    def is_cancellable(self):
        return self.status in [self.Status.BOOKED, self.Status.CONFIRMED]

                                                            ###---####

class SlotEngine:

    def __init__(self, target_date: date, service: Service):
        self.target_date = target_date
        self.service = service
        self.open_time = time(
            hour=getattr(settings, 'SALON_OPEN_HOUR', 10),
            minute=0
        )
        self.close_time = time(
            hour=getattr(settings, 'SALON_CLOSE_HOUR', 20),
            minute=0
        )
        self.interval = getattr(settings, 'SLOT_INTERVAL_MINUTES', 15)

    def _get_existing_bookings(self):
        #call bookings for the day as time tuples
        bookings = Appointment.objects.filter(
            date=self.target_date,
            status__in=[
                Appointment.Status.BOOKED,
                Appointment.Status.CONFIRMED,
            ]
        ).values_list('start_time', 'end_time')
        return list(bookings)

    def _generate_candidate_starts(self):
        # Make list of all the times it could start
        candidates = []
        cursor = datetime.combine(self.target_date, self.open_time)
        close_dt = datetime.combine(self.target_date, self.close_time)
        duration = timedelta(minutes=self.service.duration_minutes)

        while cursor + duration <= close_dt:
            candidates.append(cursor.time())
            cursor += timedelta(minutes=self.interval)

        return candidates

    def _overlaps(self, new_start: time, new_end: time, booked_start: time, booked_end: time) -> bool:
        return new_start < booked_end and new_end > booked_start

    def _is_past(self, slot_time: time) -> bool:
        today = timezone.localdate()
        if self.target_date < today:
            return True
        if self.target_date == today:
            now = timezone.localtime().time()
            buffer = (datetime.combine(today, now) + timedelta(minutes=30)).time()
            return slot_time < buffer
        return False

    def get_available_slots(self) -> list[dict]:
       #Main method Returns list of dicts: [{'start': '10:00', 'end': '10:45',...]
        existing_bookings = self._get_existing_bookings()
        candidates = self._generate_candidate_starts()
        available = []

        for start in candidates:
            if self._is_past(start):
                continue

            start_dt = datetime.combine(self.target_date, start)
            end_dt = start_dt + timedelta(minutes=self.service.duration_minutes)
            end = end_dt.time()

            conflict = any(
                self._overlaps(start, end, booked_start, booked_end)
                for booked_start, booked_end in existing_bookings
            )

            if not conflict:
                available.append({
                    'start': start.strftime('%H:%M'),
                    'end': end.strftime('%H:%M'),
                    'label': start.strftime('%I:%M %p').lstrip('0'),
                })

        return available
