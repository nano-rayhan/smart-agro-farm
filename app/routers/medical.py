from datetime import date
from decimal import Decimal
import uuid

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Farm, Cattle, MedicalRecord, Vaccination, Expense

router = APIRouter(prefix="/medical", tags=["Medical & Vaccination"])
templates = Jinja2Templates(directory="app/templates")


def get_farm(user, db: Session) -> Farm:
    farm = db.scalar(select(Farm).where(
        Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)
    ))
    if not farm:
        raise HTTPException(status_code=403, detail="আপনার সক্রিয় Farm পাওয়া যায়নি।")
    return farm


@router.get("")
def medical_home(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    medical_rows = db.scalars(select(MedicalRecord).where(
        MedicalRecord.farm_id == farm.id
    ).order_by(desc(MedicalRecord.treatment_date), desc(MedicalRecord.created_at)).limit(200)).all()
    vaccination_rows = db.scalars(select(Vaccination).where(
        Vaccination.farm_id == farm.id
    ).order_by(Vaccination.next_due_date.is_(None), Vaccination.next_due_date, desc(Vaccination.vaccination_date)).limit(200)).all()
    cattle_ids = {r.cattle_id for r in medical_rows} | {r.cattle_id for r in vaccination_rows}
    cattle_rows = db.scalars(select(Cattle).where(Cattle.farm_id == farm.id, Cattle.id.in_(cattle_ids))).all() if cattle_ids else []
    cattle_map = {c.id: c for c in cattle_rows}
    total_cost = db.scalar(select(func.coalesce(func.sum(MedicalRecord.cost), 0)).where(MedicalRecord.farm_id == farm.id)) or 0
    return templates.TemplateResponse(request, "medical/index.html", {
        "user": user, "farm": farm, "medical_rows": medical_rows,
        "vaccination_rows": vaccination_rows, "cattle_map": cattle_map,
        "total_cost": total_cost, "today": date.today(),
        "message": request.query_params.get("message")
    })


@router.get("/record/new")
def medical_form(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    cattle = db.scalars(select(Cattle).where(Cattle.farm_id == farm.id).order_by(Cattle.serial_number)).all()
    return templates.TemplateResponse(request, "medical/record_form.html", {
        "user": user, "farm": farm, "cattle": cattle, "today": date.today(),
        "message": request.query_params.get("message")
    })


@router.post("/record/new")
def medical_create(
    cattle_id: uuid.UUID = Form(...), treatment_date: date = Form(...),
    disease_name: str = Form(...), description: str = Form(""),
    treatment_details: str = Form(""), medicine_name: str = Form(""),
    cost: Decimal = Form(Decimal("0")),
    user=Depends(get_current_user), db: Session = Depends(get_db),
):
    farm = get_farm(user, db)
    cattle = db.scalar(select(Cattle).where(Cattle.id == cattle_id, Cattle.farm_id == farm.id))
    disease_name = disease_name.strip()
    if not cattle or not disease_name or cost < 0:
        return RedirectResponse("/medical/record/new?message=সঠিক চিকিৎসার তথ্য দিন", status_code=303)
    record = MedicalRecord(
        farm_id=farm.id, cattle_id=cattle.id, treatment_date=treatment_date,
        disease_name=disease_name, description=description.strip() or None,
        treatment_details=treatment_details.strip() or None,
        medicine_name=medicine_name.strip() or None, cost=cost,
    )
    db.add(record)
    if cost > 0:
        db.add(Expense(
            farm_id=farm.id, expense_date=treatment_date, category="গরুর চিকিৎসা",
            amount=cost, description=f"{cattle.serial_number}: {disease_name}",
            source_type="medical_record", source_id=record.id,
        ))
    db.commit()
    return RedirectResponse("/medical?message=চিকিৎসার রেকর্ড সংরক্ষণ হয়েছে", status_code=303)


@router.get("/vaccination/new")
def vaccination_form(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    cattle = db.scalars(select(Cattle).where(Cattle.farm_id == farm.id).order_by(Cattle.serial_number)).all()
    return templates.TemplateResponse(request, "medical/vaccination_form.html", {
        "user": user, "farm": farm, "cattle": cattle, "today": date.today(),
        "message": request.query_params.get("message")
    })


@router.post("/vaccination/new")
def vaccination_create(
    cattle_id: uuid.UUID = Form(...), vaccine_name: str = Form(...),
    vaccination_date: date = Form(...), next_due_date: date | None = Form(None),
    notes: str = Form(""), user=Depends(get_current_user), db: Session = Depends(get_db),
):
    farm = get_farm(user, db)
    cattle = db.scalar(select(Cattle).where(Cattle.id == cattle_id, Cattle.farm_id == farm.id))
    vaccine_name = vaccine_name.strip()
    if not cattle or not vaccine_name or (next_due_date and next_due_date < vaccination_date):
        return RedirectResponse("/medical/vaccination/new?message=সঠিক টিকার তথ্য দিন", status_code=303)
    db.add(Vaccination(
        farm_id=farm.id, cattle_id=cattle.id, vaccine_name=vaccine_name,
        vaccination_date=vaccination_date, next_due_date=next_due_date,
        notes=notes.strip() or None,
    ))
    db.commit()
    return RedirectResponse("/medical?message=টিকার রেকর্ড সংরক্ষণ হয়েছে", status_code=303)
