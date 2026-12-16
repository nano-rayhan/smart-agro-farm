# Phase 9 hotfix — optional cattle fields

This update fixes the 422 validation response when optional cattle fields are left blank.

Changed `app/routers/cattle.py` so empty `date_of_birth`, `purchase_date`, `purchase_price`, and `current_weight` form values are converted to `None` before database save. Invalid non-empty values return a Bengali validation message instead of a raw FastAPI validation JSON response.

Apply this update to the Phase 9 project folder, keeping your existing `.env`. No database migration is required.

Restart the server after replacing the files:

```powershell
uvicorn app.main:app --reload
```
