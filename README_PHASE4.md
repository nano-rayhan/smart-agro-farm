# Smart Agro Farm — Phase 4: Milk Production & Sales

## Features
- Farm-isolated daily milk production records per female cattle (morning/evening)
- Duplicate daily record protection per cattle (existing Phase 1 unique constraint)
- Milk sale records with quantity, rate, buyer and payment status (paid/due/partial)
- Today production/sales summary and outstanding sale value
- Dashboard today production indicator

## Update your project
1. Back up your current Phase 3 folder first.
2. Extract this ZIP. It contains the complete project folder. Use it as your new working project folder, preserving your existing `.env` file and `.venv` if desired.
3. Ensure `app/uploads` exists (PowerShell: `mkdir app\uploads`).
4. Activate venv and install dependencies: `pip install -r requirements.txt`.
5. No new database tables or migration are required: `milk_records` and `milk_sales` were already created in Phase 1. Keep using the same database.
6. Run `uvicorn app.main:app --reload`. Login, then open `http://127.0.0.1:8000/milk`.

## Notes
- Female active cattle are selectable for production entry.
- Each cattle can have one production record per date; duplicate attempts are rejected.
- Payment status is recorded; partial payment amount tracking and editing/deleting records are not included in this phase.
- Development starter only; apply CSRF protection, rate limiting, audit logging and HTTPS before deployment.
