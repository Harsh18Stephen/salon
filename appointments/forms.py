from django import forms
from django.utils import timezone
from datetime import date, datetime, time
from services.models import Service
from .models import Appointment


class BookingForm(forms.Form):

    name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Your full name', 'autocomplete': 'name'})
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': '10-digit mobile number', 'autocomplete': 'tel'})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'placeholder': 'Optional — for confirmation email'})
    )
    service = forms.ModelChoiceField(
        queryset=Service.objects.filter(is_active=True),
        empty_label="Select a service"
    )
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        input_formats=['%Y-%m-%d']
    )
    start_time = forms.CharField(
        widget=forms.HiddenInput(),
        help_text="Populated by slot picker"
    )
    payment_mode = forms.ChoiceField(
        choices=[
            ('pay_at_salon', 'Pay at Salon'),
            ('prepaid', 'Pay Now (Online)'),
        ]
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 2, 'placeholder': 'Any special requests?'})
    )

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip().replace(' ', '').replace('-', '')
        if not phone.lstrip('+').isdigit():
            raise forms.ValidationError("Enter a valid phone number.")
        return phone

    def clean_date(self):
        selected_date = self.cleaned_data['date']
        if selected_date < date.today():
            raise forms.ValidationError("You cannot book for a past date.")
        return selected_date

    def clean(self):
        cleaned = super().clean()
        service = cleaned.get('service')
        selected_date = cleaned.get('date')
        start_time_str = cleaned.get('start_time')

        if service and selected_date and start_time_str:
            try:
                start_time = datetime.strptime(start_time_str, '%H:%M').time()
            except ValueError:
                raise forms.ValidationError("Invalid time slot selected.")


            from appointments.models import SlotEngine
            engine = SlotEngine(target_date=selected_date, service=service)
            available = [slot['start'] for slot in engine.get_available_slots()]

            if start_time_str not in available:
                raise forms.ValidationError(
                    "This slot was just taken. Please go back and choose another time."
                )
            cleaned['start_time_obj'] = start_time

        return cleaned

# Admin form for updating appointment status and notes
class AppointmentStatusForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['status', 'notes']
