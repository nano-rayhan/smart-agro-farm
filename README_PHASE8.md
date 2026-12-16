# Phase 8 — Feed Management & Inventory

## Features
- Farm-scoped feed type setup (kg, bag, liter, piece)
- Feed purchases with quantity, unit price and calculated total
- Purchase expense automatically recorded in the existing `expenses` table
- Feed consumption records
- Current stock = total purchases - total consumption
- Prevents recording consumption above available stock
- Added Feed & Inventory links to the global navigation and dashboard

## Run
Use this as the complete project folder, copy your existing Phase 7 `.env` into this folder, then:

```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/feed` or use the dashboard navigation.

## Database
No migration is needed. Phase 1 already defines `feed_types`, `feed_purchases`, `feed_consumptions`, and `expenses`.

## Notes
- Stock is calculated from purchase and consumption records, not manually edited.
- Stock quantities of different units are displayed as a simple sum; compare stock per feed item and unit, not the grand total across mixed units.
- Syntax/compile and archive checks are performed; verify runtime behavior with your own PostgreSQL database.
