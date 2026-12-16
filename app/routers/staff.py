from datetime import date
from decimal import Decimal
import uuid

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Farm, Staff, SalaryPayment, Expense

router = APIRouter(prefix="/staff", tags=["Staff & Salary"])
templates = Jinja2Templates(directory="app/templates")


def current_farm(user, db: Session) -> Farm:
    farm = db.scalar(select(Farm).where(Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)))
    if not farm:
        raise HTTPException(status_code=403, detail="সক্রিয় খামার পাওয়া যায়নি।")
    return farm


@router.get("")
def staff_home(request: Request, user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm = current_farm(user, db)
    staff = db.scalars(select(Staff).where(Staff.farm_id == farm.id).order_by(Staff.is_active.desc(), Staff.name)).all()
    month = date.today().strftime("%Y-%m")
    paid_month = db.scalar(select(func.coalesce(func.sum(SalaryPayment.amount), 0)).where(SalaryPayment.farm_id == farm.id, SalaryPayment.payment_month == month)) or 0
    payments = db.scalars(select(SalaryPayment).where(SalaryPayment.farm_id == farm.id).order_by(desc(SalaryPayment.payment_date), desc(SalaryPayment.created_at)).limit(100)).all()
    staff_map = {x.id: x for x in staff}
    return templates.TemplateResponse(request, "staff/index.html", {"user":user,"farm":farm,"staff":staff,"payments":payments,"staff_map":staff_map,"paid_month":paid_month,"month":month,"today":date.today(),"message":request.query_params.get("message")})


@router.get("/new")
def staff_new(request: Request, user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm=current_farm(user,db)
    return templates.TemplateResponse(request,"staff/form.html",{"user":user,"farm":farm,"member":None,"message":request.query_params.get("message")})


@router.post("/new")
def staff_create(name:str=Form(...), mobile:str=Form(...), role:str=Form(...), monthly_salary:Decimal=Form(...), address:str=Form(""), user=Depends(get_current_user), db:Session=Depends(get_db)):
    farm=current_farm(user,db); name=name.strip(); mobile=mobile.strip(); role=role.strip()
    if not name or not mobile or not role or monthly_salary < 0:
        return RedirectResponse("/staff/new?message=সঠিক তথ্য দিন",303)
    db.add(Staff(farm_id=farm.id,name=name,mobile=mobile,role=role,monthly_salary=monthly_salary,address=address.strip() or None))
    try: db.commit()
    except IntegrityError:
        db.rollback(); return RedirectResponse("/staff/new?message=এই মোবাইল নম্বরের কর্মচারী আগে থেকেই আছে",303)
    return RedirectResponse("/staff?message=কর্মচারী যোগ হয়েছে",303)


@router.get("/{staff_id}/edit")
def staff_edit_form(staff_id:uuid.UUID,request:Request,user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=current_farm(user,db); member=db.scalar(select(Staff).where(Staff.id==staff_id,Staff.farm_id==farm.id))
    if not member: raise HTTPException(404,"কর্মচারী পাওয়া যায়নি")
    return templates.TemplateResponse(request,"staff/form.html",{"user":user,"farm":farm,"member":member,"message":None})


@router.post("/{staff_id}/edit")
def staff_edit(staff_id:uuid.UUID,name:str=Form(...),mobile:str=Form(...),role:str=Form(...),monthly_salary:Decimal=Form(...),address:str=Form(""),user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=current_farm(user,db); member=db.scalar(select(Staff).where(Staff.id==staff_id,Staff.farm_id==farm.id))
    if not member: raise HTTPException(404,"কর্মচারী পাওয়া যায়নি")
    if not name.strip() or not mobile.strip() or not role.strip() or monthly_salary<0:
        return RedirectResponse(f"/staff/{staff_id}/edit?message=সঠিক তথ্য দিন",303)
    member.name=name.strip(); member.mobile=mobile.strip(); member.role=role.strip(); member.monthly_salary=monthly_salary; member.address=address.strip() or None
    try: db.commit()
    except IntegrityError:
        db.rollback(); return RedirectResponse(f"/staff/{staff_id}/edit?message=মোবাইল নম্বরটি অন্য কর্মচারীর",303)
    return RedirectResponse("/staff?message=কর্মচারীর তথ্য আপডেট হয়েছে",303)


@router.post("/{staff_id}/toggle")
def staff_toggle(staff_id:uuid.UUID,user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=current_farm(user,db); member=db.scalar(select(Staff).where(Staff.id==staff_id,Staff.farm_id==farm.id))
    if not member: raise HTTPException(404,"কর্মচারী পাওয়া যায়নি")
    member.is_active=not member.is_active; db.commit()
    return RedirectResponse("/staff?message=কর্মচারীর অবস্থা পরিবর্তন হয়েছে",303)


@router.post("/payment/new")
def salary_payment(staff_id:uuid.UUID=Form(...),payment_date:date=Form(...),payment_month:str=Form(...),amount:Decimal=Form(...),user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=current_farm(user,db); member=db.scalar(select(Staff).where(Staff.id==staff_id,Staff.farm_id==farm.id))
    if not member or amount<=0 or len(payment_month)!=7 or payment_month[4:5]!='-' or not payment_month[:4].isdigit() or not payment_month[5:].isdigit() or not (1<=int(payment_month[5:])<=12):
        return RedirectResponse("/staff?message=বেতনের সঠিক তথ্য দিন",303)
    payment=SalaryPayment(farm_id=farm.id,staff_id=member.id,payment_date=payment_date,payment_month=payment_month,amount=amount)
    db.add(payment)
    db.add(Expense(farm_id=farm.id,expense_date=payment_date,category="বেতন",amount=amount,description=f"{member.name} — {payment_month} মাসের বেতন",source_type="salary_payment",source_id=payment.id))
    db.commit()
    return RedirectResponse("/staff?message=বেতন প্রদান ও খরচের হিসাব সংরক্ষিত হয়েছে",303)
