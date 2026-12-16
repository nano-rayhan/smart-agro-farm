from fastapi import FastAPI, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.config import settings
from app.database import engine, get_db
from app import models  # noqa: F401
from app.auth import get_current_user
from app.routers.auth import router as auth_router
from app.routers.cattle import router as cattle_router
from app.routers.milk import router as milk_router
from app.routers.finance import router as finance_router
from app.routers.sales import router as sales_router
from app.routers.medical import router as medical_router
from app.routers.feed import router as feed_router
from app.routers.staff import router as staff_router

app = FastAPI(title=settings.APP_NAME, version="0.2.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/uploads", StaticFiles(directory="app/uploads"), name="uploads")
templates = Jinja2Templates(directory="app/templates")
app.include_router(auth_router)
app.include_router(cattle_router)
app.include_router(milk_router)
app.include_router(finance_router)
app.include_router(sales_router)
app.include_router(medical_router)
app.include_router(feed_router)
app.include_router(staff_router)

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/auth/login", status_code=303)

@app.get("/health", tags=["System"])
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except SQLAlchemyError:
        return {"status": "error", "database": "unavailable"}

@app.get("/dashboard", include_in_schema=False)
def dashboard(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = db.get(models.Farm, user.farm_id) if user.farm_id else None
    cattle_count = 0
    milk_today = 0
    if farm:
        cattle_count = db.scalar(text("SELECT COUNT(*) FROM cattle WHERE farm_id = :farm_id AND status = 'active'"), {"farm_id": str(farm.id)}) or 0
    if farm:
        milk_today = db.scalar(text("SELECT COALESCE(SUM(total_milk), 0) FROM milk_records WHERE farm_id = :farm_id AND record_date = CURRENT_DATE"), {"farm_id": str(farm.id)}) or 0
    return templates.TemplateResponse(request, "dashboard.html", {"user": user, "farm": farm, "cattle_count": cattle_count, "milk_today": milk_today})
