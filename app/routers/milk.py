from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.auth import get_current_user
from app.database import get_db
from app.models import Farm, Cattle, MilkRecord, MilkSale

router = APIRouter(prefix="/milk", tags=["Milk Management"])
templates = Jinja2Templates(directory="app/templates")

def farm_for(user, db):
    farm = db.scalar(select(Farm).where(Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)))
    if not farm: raise HTTPException(status_code=403, detail="সক্রিয় Farm পাওয়া যায়নি।")
    return farm

@router.get("")
def milk_home(request: Request, user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm=farm_for(user,db)
    today=date.today()
    production=db.scalar(select(func.coalesce(func.sum(MilkRecord.total_milk),0)).where(MilkRecord.farm_id==farm.id, MilkRecord.record_date==today)) or 0
    sales=db.scalar(select(func.coalesce(func.sum(MilkSale.quantity_liters),0)).where(MilkSale.farm_id==farm.id, MilkSale.sale_date==today)) or 0
    due=db.scalar(select(func.coalesce(func.sum(MilkSale.total_amount),0)).where(MilkSale.farm_id==farm.id, MilkSale.payment_status.in_(["due","partial"]))) or 0
    records=db.scalars(select(MilkRecord).where(MilkRecord.farm_id==farm.id).order_by(desc(MilkRecord.record_date),desc(MilkRecord.created_at)).limit(50)).all()
    sales_rows=db.scalars(select(MilkSale).where(MilkSale.farm_id==farm.id).order_by(desc(MilkSale.sale_date),desc(MilkSale.created_at)).limit(50)).all()
    return templates.TemplateResponse(request,"milk/index.html",{"user":user,"farm":farm,"today":today,"production":production,"sales":sales,"due":due,"records":records,"sales_rows":sales_rows,"message":request.query_params.get("message")})

@router.get("/production/new")
def production_page(request:Request,user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=farm_for(user,db); cattle=db.scalars(select(Cattle).where(Cattle.farm_id==farm.id,Cattle.status=="active",Cattle.cattle_type=="গাভী").order_by(Cattle.serial_number)).all()
    return templates.TemplateResponse(request,"milk/production_form.html",{"request":request,"user":user,"farm":farm,"cattle":cattle,"today":date.today(),"message":request.query_params.get("message")})

@router.post("/production/new")
def production_create(request:Request,cattle_id:UUID=Form(...),record_date:date=Form(...),morning_milk:Decimal=Form(...),afternoon_milk:Decimal=Form(...),user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=farm_for(user,db)
    cattle=db.scalar(select(Cattle).where(Cattle.id==cattle_id,Cattle.farm_id==farm.id,Cattle.status=="active",Cattle.cattle_type=="গাভী"))
    if not cattle or morning_milk<0 or afternoon_milk<0 or morning_milk+afternoon_milk<=0:
        return RedirectResponse("/milk/production/new?message=সঠিক গরু ও দুধের পরিমাণ দিন",303)
    item=MilkRecord(farm_id=farm.id,cattle_id=cattle.id,record_date=record_date,morning_milk=morning_milk,afternoon_milk=afternoon_milk,total_milk=morning_milk+afternoon_milk)
    db.add(item)
    try: db.commit()
    except IntegrityError:
        db.rollback(); return RedirectResponse("/milk/production/new?message=এই গরুর এই তারিখের রেকর্ড আগে থেকেই আছে",303)
    return RedirectResponse("/milk?message=দুধ উৎপাদনের রেকর্ড সংরক্ষণ হয়েছে",303)

@router.get("/sales/new")
def sale_page(request:Request,user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=farm_for(user,db)
    return templates.TemplateResponse(request,"milk/sale_form.html",{"request":request,"user":user,"farm":farm,"today":date.today(),"message":request.query_params.get("message")})

@router.post("/sales/new")
def sale_create(request:Request,sale_date:date=Form(...),quantity_liters:Decimal=Form(...),rate_per_liter:Decimal=Form(...),buyer_name:str=Form(""),payment_status:str=Form(...),user=Depends(get_current_user),db:Session=Depends(get_db)):
    farm=farm_for(user,db)
    if quantity_liters<=0 or rate_per_liter<0 or payment_status not in {"paid","due","partial"}:
        return RedirectResponse("/milk/sales/new?message=সঠিক বিক্রির তথ্য দিন",303)
    total=quantity_liters*rate_per_liter
    item=MilkSale(farm_id=farm.id,sale_date=sale_date,quantity_liters=quantity_liters,rate_per_liter=rate_per_liter,total_amount=total,buyer_name=buyer_name.strip() or None,payment_status=payment_status)
    db.add(item); db.commit()
    return RedirectResponse("/milk?message=দুধ বিক্রির তথ্য সংরক্ষণ হয়েছে",303)
