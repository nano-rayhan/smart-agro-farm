# Smart Agro Farm — Phase 2 (Authentication)

## Included
- Mobile number + password registration and login (no email)
- bcrypt password hashing
- JWT stored in an HTTP-only cookie
- Logout and protected dashboard
- Owner registration creates a farm and links it to the owner
- Existing Phase 1 SQLAlchemy models and Alembic files are retained

## Setup (Windows PowerShell)
1. Extract this ZIP and open the project folder.
2. Activate your existing virtual environment, or create one:
   `python -m venv .venv`
   ` .venv\Scripts\Activate.ps1`
3. Install dependencies: `pip install -r requirements.txt`
4. Keep your existing `.env` in this folder. It must contain `APP_NAME`, `APP_ENV`, `SECRET_KEY`, and `DATABASE_URL`.
5. Start the app: `uvicorn app.main:app --reload`
6. Open `http://127.0.0.1:8000` and register using your mobile number.

The app uses the existing database tables. Do not run `alembic revision` or `alembic upgrade` for this phase; no database schema changes are required. Existing table `users` must contain `full_name`, `mobile`, `password_hash`, `role`, `farm_id`, `is_active`, `created_at`, and `updated_at`; `farms` must contain the fields in the Phase 1 models.

## Important security notes
- `secure=False` is for local HTTP development only. Enable HTTPS and set it to `True` before deployment.
- Use a long random `SECRET_KEY`; never share `.env` publicly.
- This is a development starter, not a production security audit. Add CSRF protection, rate limiting, password reset, and HTTPS deployment controls before public launch.
