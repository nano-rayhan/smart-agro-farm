# Phase 6 — Cattle Sales Management

Adds a farm-scoped cattle sales workflow using the existing `cattle_sales`, `cattle`, and `income` tables.

## Features
- Create cattle sale records with date, buyer, mobile, price, and payment status.
- Only active cattle belonging to the logged-in owner's farm can be sold.
- A successful sale marks that cattle as `sold` and preserves its history.
- Prevents recording a second sale for the same cattle (database uniqueness constraint).
- Lists sales and shows total recorded sale value and outstanding due/partial sale value.
- Fully paid sales are automatically added to the existing income ledger. Due/partial sales are not counted as received income.

## Run
Use this project folder as the next version of the existing project. Copy your existing `.env` file into the project root, activate your virtual environment, then run:

```powershell
pip install -r requirements.txt
mkdir app\uploads
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/sales` after login.

## Database
No new table or migration is introduced. Phase 1 already defines `cattle_sales`, `cattle`, and `income`. Continue using the same PostgreSQL database.

## Note
The project files were syntax-checked and the ZIP archive was validated. Runtime integration against your local PostgreSQL database has not been performed here. Due/partial payments are tracked as a status only; when the remaining money is received, record the received amount in Finance manually.
