from django import forms

from .models import Clinic, Doctor, DoctorAvailability


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = (
            "full_name",
            "specialty",
            "email",
            "phone",
            "license_number",
            "is_active",
        )


class ClinicForm(forms.ModelForm):
    class Meta:
        model = Clinic
        fields = ("owner", "name", "address", "phone")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, doctor_user=None, **kwargs):
        super().__init__(*args, **kwargs)
        doctor = getattr(doctor_user, "doctor_profile", None)
        if doctor:
            self.fields.pop("owner")
        elif doctor_user and not doctor_user.is_staff:
            self.fields["owner"].queryset = Doctor.objects.filter(is_active=True)


class DoctorAvailabilityForm(forms.ModelForm):
    class Meta:
        model = DoctorAvailability
        fields = (
            "doctor",
            "clinic",
            "weekday",
            "start_time",
            "end_time",
            "available_from",
            "available_until",
        )
        widgets = {
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
            "available_from": forms.DateInput(attrs={"type": "date"}),
            "available_until": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, doctor_user=None, **kwargs):
        super().__init__(*args, **kwargs)
        doctor = getattr(doctor_user, "doctor_profile", None)
        self.doctor_profile = doctor
        if doctor:
            self.fields.pop("doctor")
            self.fields["clinic"].queryset = Clinic.objects.filter(owner=doctor)
        else:
            if doctor_user and not doctor_user.is_staff:
                self.fields["doctor"].queryset = Doctor.objects.filter(is_active=True)
                self.fields["clinic"].queryset = Clinic.objects.filter(
                    owner__is_active=True
                )

    def clean(self):
        cleaned_data = super().clean()
        if self.doctor_profile:
            self.instance.doctor = self.doctor_profile
        return cleaned_data
