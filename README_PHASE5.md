# Phase 5 — Income & Expense Management

## Features
- Farm-scoped income and expense records (tenant isolation).
- Add income and expense with date, category, amount and optional description.
- Current-month income, expense and net balance summary.
- Recent income and expense tables.
- Uses the existing `income` and `expenses` tables from Phase 1. No database migration is required.

## Run
1. Copy your existing `.env` into this project folder.
2. From the project root, run `pip install -r requirements.txt`.
3. Ensure `app/uploads` exists (PowerShell: `mkdir app\\uploads`).
4. Run `uvicorn app.main:app --reload`.
5. Open `http://127.0.0.1:8000/finance` after logging in.

This is a local development feature, not production-hardened. Test against your own database before relying on financial totals.
