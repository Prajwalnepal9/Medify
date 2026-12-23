from django import forms
from django.core.validators import MinValueValidator

from apps.appointments.models import Appointment

from .models import Invoice


class InvoiceForm(forms.ModelForm):
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )

    class Meta:
        model = Invoice
        fields = (
            "patient",
            "appointment",
            "amount",
            "status",
            "issued_on",
            "due_date",
            "notes",
        )
        widgets = {
            "issued_on": forms.DateInput(attrs={"type": "date"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["appointment"].queryset = Appointment.objects.select_related(
            "patient", "doctor"
        )
        self.fields["appointment"].required = False

    def clean(self):
        cleaned_data = super().clean()
        patient = cleaned_data.get("patient")
        appointment = cleaned_data.get("appointment")
        if appointment and patient and appointment.patient_id != patient.id:
            self.add_error(
                "appointment",
                "Choose an appointment belonging to the selected patient.",
            )
        return cleaned_data
