from django import forms

from .models import Doctor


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
