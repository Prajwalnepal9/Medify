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
        issued_on = cleaned_data.get("issued_on")
        due_date = cleaned_data.get("due_date")
        if appointment and patient and appointment.patient_id != patient.id:
            self.add_error(
                "appointment",
                "Choose an appointment belonging to the selected patient.",
            )
        if issued_on and due_date and due_date < issued_on:
            self.add_error("due_date", "The due date cannot be before the issue date.")
        return cleaned_data
