from datetime import date
from decimal import Decimal, InvalidOperation
import uuid

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Cattle, CattleSale, Farm, Income

router = APIRouter(prefix="/sales", tags=["Cattle Sales"])
templates = Jinja2Templates(directory="app/templates")


def current_farm(user, db: Session) -> Farm:
    farm = db.scalar(select(Farm).where(
        Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)
    ))
    if not farm:
        raise HTTPException(status_code=403, detail="আপনার সক্রিয় Farm পাওয়া যায়নি।")
    return farm


@router.get("")
def sales_home(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db)
    sales = db.scalars(
        select(CattleSale).where(CattleSale.farm_id == farm.id)
        .order_by(desc(CattleSale.sale_date), desc(CattleSale.created_at)).limit(200)
    ).all()
    total_sales = db.scalar(select(func.coalesce(func.sum(CattleSale.sale_price), 0)).where(CattleSale.farm_id == farm.id)) or 0
    due_sales = db.scalar(select(func.coalesce(func.sum(CattleSale.sale_price), 0)).where(
        CattleSale.farm_id == farm.id, CattleSale.payment_status.in_(["due", "partial"])
    )) or 0
    return templates.TemplateResponse(request, "sales/index.html", {
        "user": user, "farm": farm, "sales": sales, "total_sales": total_sales,
        "due_sales": due_sales, "message": request.query_params.get("message")
    })


@router.get("/new")
def sale_form(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db)
    cattle = db.scalars(select(Cattle).where(
        Cattle.farm_id == farm.id, Cattle.status == "active"
    ).order_by(Cattle.serial_number)).all()
    return templates.TemplateResponse(request, "sales/form.html", {
        "user": user, "farm": farm, "cattle": cattle, "today": date.today(),
        "message": request.query_params.get("message")
    })


@router.post("/new")
def sale_create(
    cattle_id: uuid.UUID = Form(...), sale_date: date = Form(...),
    buyer_name: str = Form(...), buyer_mobile: str = Form(""),
    sale_price: Decimal = Form(...), payment_status: str = Form("paid"),
    user=Depends(get_current_user), db: Session = Depends(get_db),
):
    farm = current_farm(user, db)
    buyer_name = buyer_name.strip()
    if not buyer_name or sale_price <= 0 or payment_status not in {"paid", "due", "partial"}:
        return RedirectResponse("/sales/new?message=সঠিক বিক্রির তথ্য দিন", status_code=303)

    cattle = db.scalar(select(Cattle).where(
        Cattle.id == cattle_id, Cattle.farm_id == farm.id, Cattle.status == "active"
    ).with_for_update())
    if not cattle:
        return RedirectResponse("/sales/new?message=সক্রিয় গরুটি পাওয়া যায়নি", status_code=303)

    try:
        sale = CattleSale(
            farm_id=farm.id, cattle_id=cattle.id, sale_date=sale_date,
            buyer_name=buyer_name, buyer_mobile=buyer_mobile.strip() or None,
            sale_price=sale_price, payment_status=payment_status,
        )
        db.add(sale)
        cattle.status = "sold"
        # Count a sale as income only when the full payment is marked paid.
        if payment_status == "paid":
            db.add(Income(
                farm_id=farm.id, income_date=sale_date, category="গরু বিক্রি",
                amount=sale_price, description=f"গরু {cattle.serial_number} বিক্রি — {buyer_name}",
                source_type="cattle_sale", source_id=sale.id,
            ))
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse("/sales/new?message=এই গরুর বিক্রির রেকর্ড আগে থেকেই আছে", status_code=303)
    return RedirectResponse("/sales?message=গরু বিক্রির তথ্য সংরক্ষণ হয়েছে", status_code=303)
