# Phase 9 — Staff & Salary Management

## Features
- Farm-scoped staff create, edit, activate/deactivate.
- Salary payment history by payment month; supports multiple/partial payments.
- Every salary payment creates a matching Finance expense entry.
- Adds Staff link to the shared navigation and dashboard shortcuts.
- Fixes duplicate navigation: removes page-specific topbars from templates that already extend `base.html`; the shared navbar is rendered once.

## Run
Copy your existing `.env` into this project folder, then run:
```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000/staff`.

No migration is required if Phase 1's `staff` and `salary_payments` tables exist (they are already in the original schema). Use the same PostgreSQL database.
