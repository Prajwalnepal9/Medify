from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect
from django.views.generic import DeleteView


class ProtectedDeleteView(LoginRequiredMixin, DeleteView):
    protected_message = "This record is connected to other clinic records and cannot be deleted."

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, self.protected_message)
            return redirect(self.get_success_url())
