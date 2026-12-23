from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from apps.doctors.models import Clinic, Doctor, DoctorAvailability
from apps.patients.models import Patient


class SignUpForm(UserCreationForm):
    ROLE_CHOICES = (
        ("patient", "Patient"),
        ("doctor", "Doctor"),
    )
    DOCTOR_ONLY_FIELDS = (
        "specialty",
        "license_number",
        "clinic_name",
        "clinic_address",
        "clinic_phone",
        "weekday",
        "start_time",
        "end_time",
        "available_from",
        "available_until",
    )
    PATIENT_ONLY_FIELDS = ("date_of_birth", "gender", "address")

    role = forms.ChoiceField(choices=ROLE_CHOICES, label="I am registering as")
    email = forms.EmailField(required=True)
    full_name = forms.CharField(max_length=160, required=False, label="Full name")
    phone = forms.CharField(max_length=30, required=False)
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    gender = forms.ChoiceField(
        choices=(("", "Choose if you wish"), *Patient.GENDER_CHOICES),
        required=False,
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    specialty = forms.CharField(max_length=120, required=False)
    license_number = forms.CharField(max_length=80, required=False)
    clinic_name = forms.CharField(max_length=160, required=False)
    clinic_address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    clinic_phone = forms.CharField(max_length=30, required=False)
    weekday = forms.TypedChoiceField(
        choices=(("", "Choose a weekday"), *DoctorAvailability.WEEKDAY_CHOICES),
        coerce=int,
        required=False,
    )
    start_time = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={"type": "time"}),
    )
    end_time = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={"type": "time"}),
    )
    available_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    available_until = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

    def __init__(self, *args, role="patient", **kwargs):
        super().__init__(*args, **kwargs)
        self.registration_role = role if role in {"doctor", "patient"} else "patient"
        self.fields["role"].required = False
        self.fields["role"].initial = self.registration_role
        self.fields["role"].widget = forms.HiddenInput()
        fields_to_remove = (
            self.PATIENT_ONLY_FIELDS
            if self.registration_role == "doctor"
            else self.DOCTOR_ONLY_FIELDS
        )
        for field_name in fields_to_remove:
            self.fields.pop(field_name)

    def clean_role(self):
        return self.registration_role

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_license_number(self):
        license_number = self.cleaned_data.get("license_number", "").strip()
        if (
            self.cleaned_data.get("role") == "doctor"
            and Doctor.objects.filter(license_number=license_number).exists()
        ):
            raise forms.ValidationError("This license number is already registered.")
        return license_number

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        required_fields = (
            (
                "full_name",
                "phone",
                "specialty",
                "license_number",
                "clinic_name",
                "clinic_address",
                "weekday",
                "start_time",
                "end_time",
                "available_from",
            )
            if role == "doctor"
            else ("full_name", "phone")
        )
        for field_name in required_fields:
            value = cleaned_data.get(field_name)
            if value is None or value == "":
                self.add_error(field_name, "This field is required.")

        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")
        if role == "doctor" and start_time and end_time and end_time <= start_time:
            self.add_error("end_time", "End time must be after start time.")

        available_from = cleaned_data.get("available_from")
        available_until = cleaned_data.get("available_until")
        if (
            role == "doctor"
            and available_from
            and available_until
            and available_until < available_from
        ):
            self.add_error(
                "available_until",
                "End date must be on or after the start date.",
            )
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if not commit:
            return user

        from django.db import transaction

        data = self.cleaned_data
        with transaction.atomic():
            user.save()
            if data["role"] == "doctor":
                doctor = Doctor.objects.create(
                    user=user,
                    full_name=data["full_name"],
                    specialty=data["specialty"],
                    email=data["email"],
                    phone=data["phone"],
                    license_number=data["license_number"],
                    is_active=False,
                )
                clinic = Clinic.objects.create(
                    owner=doctor,
                    name=data["clinic_name"],
                    address=data["clinic_address"],
                    phone=data["clinic_phone"],
                )
                availability = DoctorAvailability(
                    doctor=doctor,
                    clinic=clinic,
                    weekday=data["weekday"],
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    available_from=data["available_from"],
                    available_until=data["available_until"],
                )
                availability.full_clean()
                availability.save()
            else:
                Patient.objects.create(
                    user=user,
                    full_name=data["full_name"],
                    email=data["email"],
                    phone=data["phone"],
                    date_of_birth=data["date_of_birth"],
                    gender=data["gender"],
                    address=data["address"],
                )
        return user
