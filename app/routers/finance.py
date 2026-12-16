from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session
from app.auth import get_current_user
from app.database import get_db
from app.models import Farm, Income, Expense

router = APIRouter(prefix="/finance", tags=["Income & Expense"])
templates = Jinja2Templates(directory="app/templates")
INCOME_CATEGORIES = ["দুধ বিক্রি", "গরু বিক্রি", "অন্যান্য"]
EXPENSE_CATEGORIES = ["খাদ্য", "চিকিৎসা", "বেতন", "বিদ্যুৎ/পানি", "পরিবহন", "অন্যান্য"]

def get_farm(user, db):
    farm = db.scalar(select(Farm).where(Farm.id == user.farm_id, Farm.owner_id == user.id, Farm.is_active.is_(True)))
    if not farm:
        raise HTTPException(status_code=403, detail="সক্রিয় Farm পাওয়া যায়নি।")
    return farm

@router.get("")
def finance_home(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_farm(user, db)
    today = date.today()
    month_start = today.replace(day=1)
    income_month = db.scalar(select(func.coalesce(func.sum(Income.amount), 0)).where(Income.farm_id == farm.id, Income.income_date >= month_start, Income.income_date <= today)) or 0
    expense_month = db.scalar(select(func.coalesce(func.sum(Expense.amount), 0)).where(Expense.farm_id == farm.id, Expense.expense_date >= month_start, Expense.expense_date <= today)) or 0
    incomes = db.scalars(select(Income).where(Income.farm_id == farm.id).order_by(desc(Income.income_date), desc(Income.created_at)).limit(100)).all()
    expenses = db.scalars(select(Expense).where(Expense.farm_id == farm.id).order_by(desc(Expense.expense_date), desc(Expense.created_at)).limit(100)).all()
    return templates.TemplateResponse(request, "finance/index.html", {"user": user, "farm": farm, "today": today, "income_month": income_month, "expense_month": expense_month, "profit_month": income_month-expense_month, "incomes": incomes, "expenses": expenses, "message": request.query_params.get("message")})

@router.get("/income/new")
def income_form(request: Request, user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm=get_farm(user,db)
    return templates.TemplateResponse(request,"finance/form.html",{"user":user,"farm":farm,"today":date.today(),"kind":"income","categories":INCOME_CATEGORIES,"message":request.query_params.get("message")})

@router.post("/income/new")
def income_create(income_date: date=Form(...), category: str=Form(...), amount: Decimal=Form(...), description: str=Form(""), user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm=get_farm(user,db)
    if category not in INCOME_CATEGORIES or amount <= 0:
        return RedirectResponse("/finance/income/new?message=সঠিক আয় তথ্য দিন",303)
    db.add(Income(farm_id=farm.id,income_date=income_date,category=category,amount=amount,description=description.strip() or None))
    db.commit()
    return RedirectResponse("/finance?message=আয়ের তথ্য সংরক্ষণ হয়েছে",303)

@router.get("/expense/new")
def expense_form(request: Request, user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm=get_farm(user,db)
    return templates.TemplateResponse(request,"finance/form.html",{"user":user,"farm":farm,"today":date.today(),"kind":"expense","categories":EXPENSE_CATEGORIES,"message":request.query_params.get("message")})

@router.post("/expense/new")
def expense_create(expense_date: date=Form(...), category: str=Form(...), amount: Decimal=Form(...), description: str=Form(""), user=Depends(get_current_user), db: Session=Depends(get_db)):
    farm=get_farm(user,db)
    if category not in EXPENSE_CATEGORIES or amount <= 0:
        return RedirectResponse("/finance/expense/new?message=সঠিক খরচের তথ্য দিন",303)
    db.add(Expense(farm_id=farm.id,expense_date=expense_date,category=category,amount=amount,description=description.strip() or None))
    db.commit()
    return RedirectResponse("/finance?message=খরচের তথ্য সংরক্ষণ হয়েছে",303)
