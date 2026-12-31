import re
from uuid import UUID
from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import (User, Farm, Cattle, WeightRecord, MilkRecord, MilkSale, Income, Expense, CattleSale, MedicalRecord, Vaccination, FeedType, FeedPurchase, FeedConsumption, Staff, SalaryPayment)
from app.security import (
    hash_password, verify_password, create_access_token, read_access_token,
    SESSION_MAX_AGE,
)
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
templates = Jinja2Templates(directory="app/templates")


def valid_mobile(value: str) -> bool:
    cleaned = re.sub(r"[\s-]", "", value)
    return bool(re.fullmatch(r"(?:\+?\d{10,15})", cleaned))


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {"message": request.query_params.get("message")})


@router.post("/register")
def register(
    request: Request,
    full_name: str = Form(...), mobile: str = Form(...), farm_name: str = Form(...),
    address: str = Form(...), password: str = Form(...), confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    full_name, mobile, farm_name, address = full_name.strip(), mobile.strip(), farm_name.strip(), address.strip()
    error = None
    if not all([full_name, mobile, farm_name, address]): error = "সব ঘর পূরণ করুন।"
    elif not valid_mobile(mobile): error = "সঠিক মোবাইল নম্বর দিন (১০-১৫ ডিজিট)।"
    elif len(password) < 8: error = "পাসওয়ার্ড কমপক্ষে ৮ অক্ষরের হতে হবে।"
    elif password != confirm_password: error = "দুইটি পাসওয়ার্ড মিলছে না।"
    elif db.scalar(select(User).where(User.mobile == mobile)): error = "এই মোবাইল নম্বর দিয়ে আগে account খোলা হয়েছে।"
    if error:
        return templates.TemplateResponse(request, "register.html", {"message": error, "form": {"full_name":full_name,"mobile":mobile,"farm_name":farm_name,"address":address}}, status_code=400)
    try:
        user = User(full_name=full_name, mobile=mobile, password_hash=hash_password(password), role="owner", is_active=True)
        db.add(user)
        db.flush()
        farm = Farm(owner_id=user.id, farm_name=farm_name, address=address, mobile=mobile, is_active=True)
        db.add(farm)
        db.flush()
        user.farm_id = farm.id
        db.commit()
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse(request, "register.html", {"message":"এই মোবাইল নম্বরটি ইতোমধ্যে ব্যবহৃত হয়েছে।"}, status_code=400)
    response = RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    set_login_cookie(response, str(user.id))
    return response


@router.get("/login", response_class=HTMLResponse)
def login_page(
    request: Request,
    db: Session = Depends(get_db),
):
    # Keep an existing valid session across browser restarts and skip the login form.
    token = request.cookies.get("smart_agro_session")
    user_id = read_access_token(token) if token else None
    if user_id:
        try:
            existing_user = db.get(User, UUID(user_id))
        except (ValueError, TypeError, AttributeError):
            existing_user = None
        if existing_user and existing_user.is_active:
            return RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    return templates.TemplateResponse(
        request, "login.html",
        {"message": request.query_params.get("message")},
    )


def set_login_cookie(response: RedirectResponse, user_id: str) -> None:
    response.set_cookie(
        "smart_agro_session",
        create_access_token(user_id),
        max_age=SESSION_MAX_AGE,
        httponly=True,
        secure=settings.APP_ENV.lower() == "production",
        samesite="lax",
        path="/",
    )


@router.post("/login")
def login(request: Request, mobile: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.mobile == mobile.strip()))
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(request, "login.html", {"message":"মোবাইল নম্বর অথবা পাসওয়ার্ড সঠিক নয়।"}, status_code=401)
    response = RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    set_login_cookie(response, str(user.id))
    return response


@router.post("/logout")
def logout():
    response = RedirectResponse("/auth/login?message=আপনি+লগআউট+করেছেন", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(
        "smart_agro_session",
        path="/",
        secure=settings.APP_ENV.lower() == "production",
        httponly=True,
        samesite="lax",
    )
    return response


@router.get("/account-settings", response_class=HTMLResponse)
def account_settings(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse(request, "account_settings.html", {"user": user, "message": request.query_params.get("message")})


@router.post("/delete-account")
def delete_account(
    request: Request,
    password: str = Form(...),
    confirmation: str = Form(...),
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != "owner":
        return RedirectResponse("/auth/account-settings?message=শুধুমাত্র Farm Owner নিজের account delete করতে পারবেন", status_code=303)
    if not verify_password(password, user.password_hash):
        return RedirectResponse("/auth/account-settings?message=পাসওয়ার্ড সঠিক নয়", status_code=303)
    if confirmation.strip() != "DELETE":
        return RedirectResponse("/auth/account-settings?message=নিশ্চিত করতে DELETE লিখুন", status_code=303)

    farm_ids = list(db.scalars(select(Farm.id).where(Farm.owner_id == user.id)).all())
    photo_names = []
    staff_user_ids = []
    if farm_ids:
        photo_names = list(db.scalars(select(Cattle.photo).where(Cattle.farm_id.in_(farm_ids), Cattle.photo.is_not(None))).all())
        staff_user_ids = list(db.scalars(
            select(Staff.user_id).where(
                Staff.farm_id.in_(farm_ids),
                Staff.user_id.is_not(None),
            )
        ).all())
        # Delete dependent rows first to satisfy the database's RESTRICT foreign keys.
        for model in (SalaryPayment, FeedConsumption, FeedPurchase, WeightRecord,
                      MilkRecord, CattleSale, MedicalRecord, Vaccination,
                      Staff, FeedType, Cattle, MilkSale, Income, Expense):
            db.execute(delete(model).where(model.farm_id.in_(farm_ids)))
        db.execute(delete(Farm).where(Farm.id.in_(farm_ids), Farm.owner_id == user.id))
    # Remove staff login accounts explicitly linked to this owner's farm as well.
    if staff_user_ids:
        db.execute(
            delete(User).where(
                User.id.in_(staff_user_ids),
                User.id != user.id,
                User.role == "staff",
            )
        )
    db.execute(delete(User).where(User.id == user.id))
    db.commit()

    # Remove this farm's cattle photos from the local upload directory.
    from pathlib import Path
    upload_dir = Path("app/uploads/cattle")
    for filename in photo_names:
        if filename:
            safe_name = Path(filename).name
            path = upload_dir / safe_name
            if path.is_file():
                try:
                    path.unlink()
                except OSError:
                    pass

    response = RedirectResponse("/auth/register?message=আপনার+account+এবং+সংশ্লিষ্ট+সব+তথ্য+স্থায়ীভাবে+মুছে+ফেলা+হয়েছে", status_code=303)
    response.delete_cookie(
        "smart_agro_session",
        path="/",
        secure=settings.APP_ENV.lower() == "production",
        httponly=True,
        samesite="lax",
    )
    return response
