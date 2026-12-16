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
from app.models import Farm, FeedType, FeedPurchase, FeedConsumption, Expense

router = APIRouter(prefix="/feed", tags=["Feed & Inventory"])
templates = Jinja2Templates(directory="app/templates")


def get_farm(user, db: Session) -> Farm:
    farm = db.scalar(select(Farm).where(
        Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)
    ))
    if not farm:
        raise HTTPException(status_code=403, detail="আপনার সক্রিয় Farm পাওয়া যায়নি।")
    return farm


def inventory_for(db: Session, farm_id):
    types = db.scalars(select(FeedType).where(FeedType.farm_id == farm_id).order_by(FeedType.name)).all()
    inventory = []
    for item in types:
        purchased = db.scalar(select(func.coalesce(func.sum(FeedPurchase.quantity), 0)).where(
            FeedPurchase.farm_id == farm_id, FeedPurchase.feed_type_id == item.id)) or Decimal("0")
        consumed = db.scalar(select(func.coalesce(func.sum(FeedConsumption.quantity), 0)).where(
            FeedConsumption.farm_id == farm_id, FeedConsumption.feed_type_id == item.id)) or Decimal("0")
        inventory.append({"feed": item, "purchased": purchased, "consumed": consumed, "stock": purchased - consumed})
    return types, inventory


@router.get("")
def feed_home(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    types, inventory = inventory_for(db, farm.id)
    purchases = db.scalars(select(FeedPurchase).where(FeedPurchase.farm_id == farm.id).order_by(
        desc(FeedPurchase.purchase_date), desc(FeedPurchase.created_at)).limit(100)).all()
    consumptions = db.scalars(select(FeedConsumption).where(FeedConsumption.farm_id == farm.id).order_by(
        desc(FeedConsumption.consumption_date), desc(FeedConsumption.created_at)).limit(100)).all()
    type_map = {t.id: t for t in types}
    total_stock = sum((x["stock"] for x in inventory), Decimal("0"))
    return templates.TemplateResponse(request, "feed/index.html", {
        "user": user, "farm": farm, "types": types, "inventory": inventory,
        "purchases": purchases, "consumptions": consumptions, "type_map": type_map,
        "total_stock": total_stock, "today": date.today(), "message": request.query_params.get("message")
    })


@router.post("/types/new")
def feed_type_create(name: str = Form(...), unit: str = Form("kg"),
                     user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    name, unit = name.strip(), unit.strip()
    if not name or len(name) > 120 or unit not in {"kg", "bag", "liter", "piece"}:
        return RedirectResponse("/feed?message=সঠিক খাবারের নাম ও একক দিন", status_code=303)
    exists = db.scalar(select(FeedType).where(FeedType.farm_id == farm.id, func.lower(FeedType.name) == name.lower()))
    if exists:
        return RedirectResponse("/feed?message=এই খাবারের নাম আগে থেকেই আছে", status_code=303)
    db.add(FeedType(farm_id=farm.id, name=name, unit=unit))
    db.commit()
    return RedirectResponse("/feed?message=নতুন খাবারের ধরন যোগ হয়েছে", status_code=303)


@router.post("/purchase/new")
def feed_purchase_create(feed_type_id: uuid.UUID = Form(...), purchase_date: date = Form(...),
                         quantity: Decimal = Form(...), unit_price: Decimal = Form(...),
                         user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    feed = db.scalar(select(FeedType).where(FeedType.id == feed_type_id, FeedType.farm_id == farm.id))
    if not feed or quantity <= 0 or unit_price < 0:
        return RedirectResponse("/feed?message=সঠিক ক্রয় তথ্য দিন", status_code=303)
    total = (quantity * unit_price).quantize(Decimal("0.01"))
    purchase = FeedPurchase(farm_id=farm.id, feed_type_id=feed.id, purchase_date=purchase_date,
                            quantity=quantity, unit_price=unit_price, total_cost=total)
    db.add(purchase)
    if total > 0:
        db.add(Expense(farm_id=farm.id, expense_date=purchase_date, category="গবাদিপশুর খাদ্য",
                       amount=total, description=f"{feed.name}: {quantity} {feed.unit}",
                       source_type="feed_purchase", source_id=purchase.id))
    db.commit()
    return RedirectResponse("/feed?message=খাদ্য ক্রয় ও স্টক আপডেট হয়েছে", status_code=303)


@router.post("/consumption/new")
def feed_consumption_create(feed_type_id: uuid.UUID = Form(...), consumption_date: date = Form(...),
                            quantity: Decimal = Form(...), user=Depends(get_current_user),
                            db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    feed = db.scalar(select(FeedType).where(FeedType.id == feed_type_id, FeedType.farm_id == farm.id))
    if not feed or quantity <= 0:
        return RedirectResponse("/feed?message=সঠিক ব্যবহারের তথ্য দিন", status_code=303)
    purchased = db.scalar(select(func.coalesce(func.sum(FeedPurchase.quantity), 0)).where(
        FeedPurchase.farm_id == farm.id, FeedPurchase.feed_type_id == feed.id)) or Decimal("0")
    consumed = db.scalar(select(func.coalesce(func.sum(FeedConsumption.quantity), 0)).where(
        FeedConsumption.farm_id == farm.id, FeedConsumption.feed_type_id == feed.id)) or Decimal("0")
    if quantity > purchased - consumed:
        return RedirectResponse("/feed?message=স্টকে পর্যাপ্ত খাবার নেই", status_code=303)
    db.add(FeedConsumption(farm_id=farm.id, feed_type_id=feed.id,
                           consumption_date=consumption_date, quantity=quantity))
    db.commit()
    return RedirectResponse("/feed?message=খাদ্য ব্যবহারের রেকর্ড সংরক্ষণ হয়েছে", status_code=303)
