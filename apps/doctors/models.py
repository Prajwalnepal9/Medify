from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Q


class Doctor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doctor_profile",
        blank=True,
        null=True,
    )
    full_name = models.CharField(max_length=160)
    specialty = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    license_number = models.CharField(max_length=80, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("full_name",)
        constraints = [
            models.UniqueConstraint(
                fields=("license_number",),
                condition=~Q(license_number=""),
                name="unique_nonempty_doctor_license",
            )
        ]

    def __str__(self):
        return f"{self.full_name} — {self.specialty}"


class Clinic(models.Model):
    owner = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="clinics",
    )
    name = models.CharField(max_length=160)
    address = models.TextField()
    phone = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class DoctorAvailability(models.Model):
    WEEKDAY_CHOICES = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="availability",
    )
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.CASCADE,
        related_name="availability",
    )
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    available_from = models.DateField()
    available_until = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ("weekday", "start_time")

    def clean(self):
        super().clean()
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after start time."})
        if (
            self.available_from
            and self.available_until
            and self.available_until < self.available_from
        ):
            raise ValidationError(
                {"available_until": "End date must be on or after the start date."}
            )
        if self.doctor_id and self.clinic_id:
            if self.clinic.owner_id != self.doctor_id:
                raise ValidationError(
                    {"clinic": "Choose a clinic owned by this doctor."}
                )
            if self.start_time and self.end_time and self.available_from:
                overlaps = DoctorAvailability.objects.filter(
                    doctor_id=self.doctor_id,
                    clinic_id=self.clinic_id,
                    weekday=self.weekday,
                    start_time__lt=self.end_time,
                    end_time__gt=self.start_time,
                )
                if self.pk:
                    overlaps = overlaps.exclude(pk=self.pk)
                if self.available_until:
                    overlaps = overlaps.filter(
                        available_from__lte=self.available_until
                    )
                overlaps = overlaps.filter(
                    Q(available_until__isnull=True)
                    | Q(available_until__gte=self.available_from)
                )
                if overlaps.exists():
                    raise ValidationError(
                        "These hours overlap another availability period."
                    )
