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

Open `http://127.0.0.1:8000/`, create an account, and sign in. The account is used to access the clinic dashboard and management pages.

## Clinic workspace

- Dashboard with patient, doctor, appointment, and invoice summaries
- Searchable patient and doctor directories
- Appointment scheduling and status tracking
- Invoice creation, status tracking, and patient association
- Django admin at `/manage/` (`/accounts/login/admin` redirects there)

Password reset messages are printed to the development console email backend.
