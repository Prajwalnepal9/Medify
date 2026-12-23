# Medify

Medify is a Django clinic-management app for organizing patients, providers, appointments, and invoices.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`, choose Patient or Doctor registration, and sign in through the shared login page.

## Clinic workspace

- Dashboard with patient, doctor, appointment, and invoice summaries
- Searchable patient and doctor directories
- Appointment scheduling and status tracking
- Invoice creation, status tracking, and patient association
- Doctor self-registration with license review, clinic locations, and weekly availability
- Django admin at `/manage/` (`/accounts/login/admin` and `/accounts/manage` redirect there)

Password reset messages are printed to the development console email backend.
Account passwords are stored with Django's BCrypt-SHA256 hasher; password
validation rejects passwords that are numeric-only.

The signup chooser at `/accounts/signup/` links to separate patient and doctor
registration pages at `/accounts/patient-signup/` and
`/accounts/doctor-signup/`. Both account types use the same login page. Doctor
applicants submit a license, specialty, clinic, and initial weekly hours; an
administrator must activate the profile after verifying the license. Approved
doctors manage their own clinics and availability and see only their assigned
patients and appointments. Patient accounts can see only their own appointments
and invoices.
