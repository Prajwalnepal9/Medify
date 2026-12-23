from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import SignUpForm


class RememberLoginView(LoginView):
    template_name = "registration/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        self.request.session.set_expiry(
            60 * 60 * 24 * 14 if self.request.POST.get("remember") else 0
        )
        return response


def signup(request):
    return render(request, "registration/signup_choose.html")


def _register(request, role):
    if request.method == "POST":
        form = SignUpForm(request.POST, role=role)
        if form.is_valid():
            user = form.save()
            if getattr(user, "doctor_profile", None):
                messages.success(
                    request,
                    "Your doctor application is submitted. Sign in now; your doctor workspace will open after an administrator approves your license.",
                )
            else:
                messages.success(request, "Your patient account has been created.")
            return redirect('login')
    else:
        form = SignUpForm(role=role)
    return render(
        request,
        "registration/signup.html",
        {"form": form, "role": role},
    )


def patient_signup(request):
    return _register(request, "patient")


def doctor_signup(request):
    return _register(request, "doctor")


@login_required
def home(request):
    from apps.appointments.models import Appointment
    from apps.billing.models import Invoice
    from apps.doctors.models import Doctor
    from apps.patients.models import Patient

    doctor = getattr(request.user, "doctor_profile", None)
    if doctor:
        if not doctor.is_active:
            return render(request, "registration/doctor_pending.html", {"doctor": doctor})
        appointments = (
            Appointment.objects.filter(doctor=doctor, status="scheduled")
            .select_related("patient", "doctor")
            .order_by("scheduled_at")
        )
        return render(
            request,
            "registration/doctor_home.html",
            {
                "doctor": doctor,
                "patient_count": Patient.objects.filter(
                    appointments__doctor=doctor
                ).distinct().count(),
                "upcoming_appointments": appointments.filter(
                    scheduled_at__date__gte=timezone.localdate()
                )[:8],
            },
        )

    patient = getattr(request.user, "patient_profile", None)
    if patient:
        from apps.appointments.models import Appointment
        from apps.billing.models import Invoice

        return render(
            request,
            "registration/patient_home.html",
            {
                "patient": patient,
                "upcoming_appointments": (
                    Appointment.objects.filter(
                        patient=patient,
                        status="scheduled",
                        scheduled_at__date__gte=timezone.localdate(),
                    )
                    .select_related("doctor", "clinic")
                    .order_by("scheduled_at")[:8]
                ),
                "recent_invoices": Invoice.objects.filter(patient=patient).order_by(
                    "-issued_on", "-id"
                )[:5],
            },
        )

    today = timezone.localdate()
    context = {
        "patient_count": Patient.objects.count(),
        "doctor_count": Doctor.objects.filter(is_active=True).count(),
        "upcoming_count": Appointment.objects.filter(
            status="scheduled",
            scheduled_at__date__gte=today,
        ).count(),
        "unpaid_count": Invoice.objects.filter(status__in=("unpaid", "overdue")).count(),
        "upcoming_appointments": (
            Appointment.objects.filter(
                status="scheduled",
                scheduled_at__date__gte=today,
            )
            .select_related("patient", "doctor")
            .order_by("scheduled_at")[:6]
        ),
        "recent_invoices": (
            Invoice.objects.select_related("patient").order_by("-issued_on", "-id")[:5]
        ),
    }
    return render(request, 'registration/home.html', context)
