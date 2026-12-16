import re
from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Farm
from app.security import hash_password, verify_password, create_access_token, SESSION_MINUTES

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
    response.set_cookie("smart_agro_session", create_access_token(str(user.id)), httponly=True, secure=False, samesite="lax", max_age=SESSION_MINUTES*60, path="/")
    return response


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"message": request.query_params.get("message")})


@router.post("/login")
def login(request: Request, mobile: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.mobile == mobile.strip()))
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(request, "login.html", {"message":"মোবাইল নম্বর অথবা পাসওয়ার্ড সঠিক নয়।"}, status_code=401)
    response = RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie("smart_agro_session", create_access_token(str(user.id)), httponly=True, secure=False, samesite="lax", max_age=SESSION_MINUTES*60, path="/")
    return response


@router.post("/logout")
def logout():
    response = RedirectResponse("/auth/login?message=আপনি+লগআউট+করেছেন", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("smart_agro_session", path="/")
    return response
