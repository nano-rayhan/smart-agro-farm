# Phase 7 — Medical Records & Vaccination Management

Phase 7 adds farm-scoped medical treatment and vaccination tracking using the existing `medical_records` and `vaccinations` tables from Phase 1.

## Features
- Record treatment date, cattle, disease/problem, medicine, treatment details, notes, and cost.
- Record vaccine name, vaccination date, next due date, and notes.
- View medical and vaccination histories for the logged-in farm only.
- Show next vaccination dates and overdue status.
- Medical costs greater than zero are automatically added to the existing expense ledger as `গরুর চিকিৎসা`, with a source reference.
- Cattle selection is validated against the active user's own farm; farm IDs are never accepted from the browser.

## Navigation fix
A shared navigation bar is now included in the common `base.html` template for every authenticated page. It links to Dashboard, Cattle, Milk, Finance, Cattle Sales, and Medical & Vaccination. The Dashboard also has direct shortcut links. The shared navigation includes Logout.

## Run
Use this Phase 7 folder as the latest combined project. Copy your existing `.env` file into this folder, activate your virtual environment, then run:

```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/dashboard` after logging in. Medical management is at `http://127.0.0.1:8000/medical`.

`app/uploads` is included so the static mount does not fail on startup.

## Database
No new tables or migrations are required. The project uses the existing `medical_records`, `vaccinations`, `expenses`, `cattle`, and `farms` tables. Continue using the same PostgreSQL database.

## Verification and limitations
Python compilation and Jinja template parsing passed, and the ZIP archive was validated. Full application import/runtime integration could not be completed in this build environment because the project's installed dependencies and local `.env`/PostgreSQL configuration are not present. Test it locally with your existing environment. The current phase records medical/vaccination history; it does not replace veterinary advice or automatically schedule external reminders.
