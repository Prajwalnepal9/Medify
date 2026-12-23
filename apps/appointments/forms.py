from django import forms
from django.db.models import Q
from django.utils import timezone

from apps.doctors.models import Clinic, DoctorAvailability

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("patient", "doctor", "clinic", "scheduled_at", "reason", "status")
        widgets = {
            "scheduled_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "reason": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, doctor_user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["scheduled_at"].input_formats = ["%Y-%m-%dT%H:%M"]
        doctors = self.fields["doctor"].queryset.filter(is_active=True)
        if self.instance.pk and self.instance.doctor_id:
            doctors = doctors | self.fields["doctor"].queryset.filter(
                pk=self.instance.doctor_id
            )
        self.fields["doctor"].queryset = doctors.distinct()
        self.fields["clinic"].queryset = Clinic.objects.filter(
            owner__is_active=True
        ).select_related("owner")
        self.fields["clinic"].required = False
        if doctor_user:
            doctor = doctor_user.doctor_profile
            self.fields["doctor"].queryset = doctors.filter(pk=doctor.pk)
            self.fields["doctor"].initial = doctor.pk
            self.fields["doctor"].disabled = True
            self.fields["clinic"].queryset = Clinic.objects.filter(owner=doctor)
            self.fields["patient"].queryset = self.fields["patient"].queryset.filter(
                appointments__doctor=doctor
            ).distinct()

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get("doctor")
        clinic = cleaned_data.get("clinic")
        scheduled_at = cleaned_data.get("scheduled_at")
        if doctor and doctor.clinics.exists() and not clinic:
            self.add_error("clinic", "Choose a clinic for this appointment.")
        if clinic and doctor and clinic.owner_id != doctor.pk:
            self.add_error("clinic", "Choose a clinic owned by the selected doctor.")
        if clinic and doctor and scheduled_at:
            scheduled_at = timezone.localtime(scheduled_at)
            available = DoctorAvailability.objects.filter(
                doctor=doctor,
                clinic=clinic,
                weekday=scheduled_at.weekday(),
                start_time__lte=scheduled_at.time(),
                end_time__gt=scheduled_at.time(),
                available_from__lte=scheduled_at.date(),
            ).filter(
                Q(available_until__isnull=True)
                | Q(available_until__gte=scheduled_at.date())
            )
            if not available.exists():
                self.add_error(
                    "scheduled_at",
                    "This doctor is not available at the selected clinic and time.",
                )
        return cleaned_data
