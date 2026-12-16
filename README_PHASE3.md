# Smart Agro Farm — Phase 3: Cattle Management

## Features
- Farm-scoped cattle list, create, update, and detail pages
- Cattle photo upload (JPG/PNG/WEBP, max 5 MB)
- Serial number uniqueness per farm
- Weight history
- Tenant isolation: every cattle and weight query is scoped to the authenticated owner farm
- Inactive action preserves referenced records/history rather than hard-deleting cattle

## Run on Windows PowerShell
1. Extract this ZIP and open `smart_agro_farm_phase3` in VS Code.
2. Copy your Phase 2 `.env` into this folder. Do not create another database.
3. Activate your venv and install dependencies: `pip install -r requirements.txt`
4. Run: `uvicorn app.main:app --reload`
5. Login at `http://127.0.0.1:8000/auth/login` then open `http://127.0.0.1:8000/cattle`.

No new database table is needed: `cattle` and `weight_records` already exist in Phase 1 models. Do not run Alembic migration for this phase.

## Notes
- This is a local development starter. Before public deployment add CSRF protection, rate limiting, stricter authorization roles, HTTPS and hardened upload/storage handling.
- The delete action intentionally marks cattle as `deceased` (inactive) so milk/medical/sales history foreign keys are not broken.
