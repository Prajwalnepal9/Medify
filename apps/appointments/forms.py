from django import forms

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("patient", "doctor", "scheduled_at", "reason", "status")
        widgets = {
            "scheduled_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "reason": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["scheduled_at"].input_formats = ["%Y-%m-%dT%H:%M"]
        doctors = self.fields["doctor"].queryset.filter(is_active=True)
        if self.instance.pk and self.instance.doctor_id:
            doctors = doctors | self.fields["doctor"].queryset.filter(
                pk=self.instance.doctor_id
            )
        self.fields["doctor"].queryset = doctors.distinct()
