import uuid
from datetime import date
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Cattle, Farm, WeightRecord

router = APIRouter(prefix="/cattle", tags=["Cattle Management"])
templates = Jinja2Templates(directory="app/templates")
UPLOAD_DIR = Path("app/uploads/cattle")
ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def parse_optional_date(value: str, field_label: str) -> Optional[date]:
    value = (value or "").strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{field_label} সঠিক তারিখ দিন।")


def parse_optional_float(value: str, field_label: str) -> Optional[float]:
    value = (value or "").strip()
    if not value:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_label} সঠিক সংখ্যা দিন।")
    if number < 0:
        raise ValueError(f"{field_label} ঋণাত্মক হতে পারবে না।")
    return number


def current_farm(user, db: Session) -> Farm:
    farm = db.scalar(select(Farm).where(Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)))
    if not farm:
        raise HTTPException(status_code=403, detail="আপনার সক্রিয় Farm পাওয়া যায়নি।")
    return farm


def get_cattle_or_404(cattle_id: uuid.UUID, farm_id: uuid.UUID, db: Session) -> Cattle:
    cattle = db.scalar(select(Cattle).where(Cattle.id == cattle_id, Cattle.farm_id == farm_id))
    if not cattle:
        raise HTTPException(status_code=404, detail="গরুটি পাওয়া যায়নি।")
    return cattle


async def save_photo(photo: Optional[UploadFile]) -> Optional[str]:
    if not photo or not photo.filename:
        return None
    suffix = ALLOWED_TYPES.get(photo.content_type or "")
    if not suffix:
        raise ValueError("শুধু JPG, PNG অথবা WEBP ছবি upload করা যাবে।")
    data = await photo.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("ছবির সাইজ সর্বোচ্চ ৫ MB হতে পারবে।")
    if not data:
        return None
    # Check common file signatures instead of trusting the browser MIME type alone.
    valid = ((suffix == ".jpg" and data.startswith(b"\xff\xd8\xff")) or
             (suffix == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n")) or
             (suffix == ".webp" and data.startswith(b"RIFF") and data[8:12] == b"WEBP"))
    if not valid:
        raise ValueError("ছবির ফাইলটি সঠিক নয়।")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{suffix}"
    (UPLOAD_DIR / filename).write_bytes(data)
    return filename


def remove_photo(filename: Optional[str]):
    if filename:
        path = UPLOAD_DIR / Path(filename).name
        if path.exists():
            path.unlink()


@router.get("", response_class=HTMLResponse)
def cattle_list(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db)
    cattle = db.scalars(select(Cattle).where(Cattle.farm_id == farm.id).order_by(desc(Cattle.created_at))).all()
    return templates.TemplateResponse(request, "cattle/list.html", {"user": user, "farm": farm, "cattle": cattle, "message": request.query_params.get("message")})


@router.get("/new", response_class=HTMLResponse)
def cattle_new_page(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db)
    return templates.TemplateResponse(request, "cattle/form.html", {"user": user, "farm": farm, "cattle": None, "message": request.query_params.get("message")})


@router.post("/new")
async def cattle_create(
    request: Request,
    serial_number: str = Form(...), name: str = Form(""), cattle_type: str = Form(...),
    breed: str = Form(""), date_of_birth: str = Form(""), source: str = Form(...),
    purchase_price: str = Form(""), purchase_date: str = Form(""),
    current_weight: str = Form(""), health_status: str = Form("healthy"),
    photo: Optional[UploadFile] = File(None), user=Depends(get_current_user), db: Session = Depends(get_db),
):
    farm = current_farm(user, db)
    serial_number = serial_number.strip()
    if not serial_number or cattle_type not in {"ষাঁড়", "গাভী", "বলদ"} or source not in {"born", "purchased"}:
        return RedirectResponse("/cattle/new?message=তথ্যগুলো সঠিকভাবে পূরণ করুন", status_code=303)
    try:
        date_of_birth = parse_optional_date(date_of_birth, "জন্ম তারিখ")
        purchase_date = parse_optional_date(purchase_date, "ক্রয়ের তারিখ")
        purchase_price = parse_optional_float(purchase_price, "ক্রয় মূল্য")
        current_weight = parse_optional_float(current_weight, "বর্তমান ওজন")
        photo_name = await save_photo(photo)
        item = Cattle(farm_id=farm.id, serial_number=serial_number, name=name.strip() or None,
                      cattle_type=cattle_type, breed=breed.strip() or None, date_of_birth=date_of_birth,
                      source=source, purchase_price=purchase_price, purchase_date=purchase_date,
                      current_weight=current_weight, health_status=health_status, status="active", photo=photo_name)
        db.add(item); db.commit()
    except ValueError as exc:
        db.rollback()
        return RedirectResponse(f"/cattle/new?message={str(exc)}", status_code=303)
    except IntegrityError:
        db.rollback()
        return RedirectResponse("/cattle/new?message=এই Serial Number আগে ব্যবহার করা হয়েছে", status_code=303)
    return RedirectResponse("/cattle?message=নতুন গরু সফলভাবে যোগ হয়েছে", status_code=303)


@router.get("/{cattle_id}", response_class=HTMLResponse)
def cattle_detail(cattle_id: uuid.UUID, request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db)
    cattle = get_cattle_or_404(cattle_id, farm.id, db)
    weights = db.scalars(select(WeightRecord).where(WeightRecord.cattle_id == cattle.id, WeightRecord.farm_id == farm.id).order_by(desc(WeightRecord.recorded_date))).all()
    return templates.TemplateResponse(request, "cattle/detail.html", {"user": user, "farm": farm, "cattle": cattle, "weights": weights, "message": request.query_params.get("message")})


@router.get("/{cattle_id}/edit", response_class=HTMLResponse)
def cattle_edit_page(cattle_id: uuid.UUID, request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db); cattle = get_cattle_or_404(cattle_id, farm.id, db)
    return templates.TemplateResponse(request, "cattle/form.html", {"user": user, "farm": farm, "cattle": cattle, "message": request.query_params.get("message")})


@router.post("/{cattle_id}/edit")
async def cattle_update(
    cattle_id: uuid.UUID, request: Request,
    serial_number: str = Form(...), name: str = Form(""), cattle_type: str = Form(...),
    breed: str = Form(""), date_of_birth: str = Form(""), source: str = Form(...),
    purchase_price: str = Form(""), purchase_date: str = Form(""),
    current_weight: str = Form(""), health_status: str = Form("healthy"),
    status: str = Form("active"), photo: Optional[UploadFile] = File(None),
    user=Depends(get_current_user), db: Session = Depends(get_db),
):
    farm = current_farm(user, db); item = get_cattle_or_404(cattle_id, farm.id, db)
    serial_number = serial_number.strip()
    if not serial_number or cattle_type not in {"ষাঁড়", "গাভী", "বলদ"} or source not in {"born", "purchased"} or status not in {"active", "sold", "deceased"}:
        return RedirectResponse(f"/cattle/{cattle_id}/edit?message=তথ্যগুলো সঠিকভাবে পূরণ করুন", status_code=303)
    try:
        date_of_birth = parse_optional_date(date_of_birth, "জন্ম তারিখ")
        purchase_date = parse_optional_date(purchase_date, "ক্রয়ের তারিখ")
        purchase_price = parse_optional_float(purchase_price, "ক্রয় মূল্য")
        current_weight = parse_optional_float(current_weight, "বর্তমান ওজন")
        new_photo = await save_photo(photo)
        item.serial_number=serial_number; item.name=name.strip() or None; item.cattle_type=cattle_type
        item.breed=breed.strip() or None; item.date_of_birth=date_of_birth; item.source=source
        item.purchase_price=purchase_price; item.purchase_date=purchase_date
        item.current_weight=current_weight; item.health_status=health_status; item.status=status
        if new_photo:
            old_photo=item.photo; item.photo=new_photo; remove_photo(old_photo)
        db.commit()
    except ValueError as exc:
        db.rollback(); return RedirectResponse(f"/cattle/{cattle_id}/edit?message={str(exc)}", status_code=303)
    except IntegrityError:
        db.rollback(); return RedirectResponse(f"/cattle/{cattle_id}/edit?message=এই Serial Number আগে ব্যবহার করা হয়েছে", status_code=303)
    return RedirectResponse(f"/cattle/{cattle_id}?message=তথ্য আপডেট হয়েছে", status_code=303)


@router.post("/{cattle_id}/delete")
def cattle_delete(cattle_id: uuid.UUID, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = current_farm(user, db); item = get_cattle_or_404(cattle_id, farm.id, db)
    # Keep history intact: mark inactive rather than physically deleting referenced cattle.
    item.status = "deceased"
    db.commit()
    return RedirectResponse("/cattle?message=গরুটিকে inactive করা হয়েছে; পুরোনো history সংরক্ষিত আছে", status_code=303)


@router.post("/{cattle_id}/weight")
def add_weight(cattle_id: uuid.UUID, recorded_date: date = Form(...), weight: float = Form(...), user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm=current_farm(user, db); item=get_cattle_or_404(cattle_id, farm.id, db)
    if weight <= 0:
        return RedirectResponse(f"/cattle/{cattle_id}?message=ওজন শূন্যের বেশি হতে হবে", status_code=303)
    db.add(WeightRecord(farm_id=farm.id, cattle_id=item.id, recorded_date=recorded_date, weight=weight))
    item.current_weight=weight; db.commit()
    return RedirectResponse(f"/cattle/{cattle_id}?message=ওজনের history যোগ হয়েছে", status_code=303)
