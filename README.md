# Smart Hospital Management System

A complete Flask REST API for hospital operations, including authentication and role-based access,
patient and doctor profiles, appointments, consultations, pharmacy inventory, billing, laboratory
tests, notifications, administration, and reports.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

The application starts at `http://localhost:5000`. The browser frontend is available at the root
URL. Open `http://localhost:5000/api` for the API overview or
`http://localhost:5000/api/health` to verify that the server is running. SQLite is the default
database. Set environment values in `.env` before production use.

## Main endpoints

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `/api/patients`
- `/api/doctors`
- `/api/appointments`
- `/api/consultations`
- `/api/pharmacy/medicines`
- `/api/billing/invoices`
- `/api/billing/payments`
- `/api/laboratory/tests`
- `/api/notifications`
- `/api/admin/users`
- `/api/reports/dashboard`

Send `Authorization: Bearer <access_token>` for protected endpoints.

## Tests

```powershell
pytest -q
```
