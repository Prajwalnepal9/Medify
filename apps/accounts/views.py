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
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your account has been created. Please log in.')
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def home(request):
    from apps.appointments.models import Appointment
    from apps.billing.models import Invoice
    from apps.doctors.models import Doctor
    from apps.patients.models import Patient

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
