import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import (
    Boolean, CheckConstraint, Date, ForeignKey, ForeignKeyConstraint,
    Index, Numeric, String, Text, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.models.base import Base, TimestampMixin, UUIDMixin


class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    mobile: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="owner", nullable=False)
    # Nullable for owner accounts; staff accounts are linked to their farm.
    farm_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("farms.id", ondelete="SET NULL", use_alter=True, name="fk_users_farm"),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Farm(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "farms"

    owner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    farm_name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    mobile: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    cattle = relationship("Cattle", back_populates="farm", cascade="all, delete-orphan")
    income_records = relationship("Income", back_populates="farm")
    expense_records = relationship("Expense", back_populates="farm")

    __table_args__ = (Index("ix_farms_owner_active", "owner_id", "is_active"),)


class Cattle(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "cattle"

    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    serial_number: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str | None] = mapped_column(String(100))
    photo: Mapped[str | None] = mapped_column(String(255))
    cattle_type: Mapped[str] = mapped_column(String(10), nullable=False)
    breed: Mapped[str | None] = mapped_column(String(100))
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    source: Mapped[str] = mapped_column(String(20), default="born", nullable=False)
    purchase_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    purchase_date: Mapped[date | None] = mapped_column(Date)
    current_weight: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    health_status: Mapped[str] = mapped_column(String(30), default="healthy", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)

    farm = relationship("Farm", back_populates="cattle")

    __table_args__ = (
        UniqueConstraint("farm_id", "serial_number", name="uq_cattle_farm_serial"),
        UniqueConstraint("id", "farm_id", name="uq_cattle_id_farm"),
        CheckConstraint("cattle_type IN ('ষাঁড়', 'গাভী', 'বলদ')", name="ck_cattle_type"),
        CheckConstraint("status IN ('active', 'sold', 'deceased')", name="ck_cattle_status"),
        CheckConstraint("source IN ('born', 'purchased')", name="ck_cattle_source"),
        CheckConstraint("current_weight IS NULL OR current_weight >= 0", name="ck_cattle_weight"),
    )


class WeightRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "weight_records"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    cattle_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    recorded_date: Mapped[date] = mapped_column(Date, nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["cattle_id", "farm_id"], ["cattle.id", "cattle.farm_id"], ondelete="RESTRICT", name="fk_weight_cattle_same_farm"),
        CheckConstraint("weight > 0", name="ck_weight_positive"),
    )


class MilkRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "milk_records"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    cattle_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    record_date: Mapped[date] = mapped_column(Date, nullable=False)
    morning_milk: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    afternoon_milk: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    total_milk: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["cattle_id", "farm_id"], ["cattle.id", "cattle.farm_id"], ondelete="RESTRICT", name="fk_milk_cattle_same_farm"),
        UniqueConstraint("farm_id", "cattle_id", "record_date", name="uq_milk_daily_cattle"),
        CheckConstraint("morning_milk >= 0 AND afternoon_milk >= 0 AND total_milk >= 0", name="ck_milk_nonnegative"),
    )


class MilkSale(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "milk_sales"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    sale_date: Mapped[date] = mapped_column(Date, nullable=False)
    quantity_liters: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    rate_per_liter: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    buyer_name: Mapped[str | None] = mapped_column(String(120))
    payment_status: Mapped[str] = mapped_column(String(20), default="paid", nullable=False)
    __table_args__ = (
        CheckConstraint("quantity_liters > 0 AND rate_per_liter >= 0 AND total_amount >= 0", name="ck_milk_sale_amounts"),
        CheckConstraint("payment_status IN ('paid', 'due', 'partial')", name="ck_milk_sale_payment"),
    )


class Income(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "income"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    income_date: Mapped[date] = mapped_column(Date, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    source_type: Mapped[str | None] = mapped_column(String(30))
    source_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True))
    farm = relationship("Farm", back_populates="income_records")
    __table_args__ = (CheckConstraint("amount > 0", name="ck_income_positive"),)


class Expense(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "expenses"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    source_type: Mapped[str | None] = mapped_column(String(30))
    source_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True))
    farm = relationship("Farm", back_populates="expense_records")
    __table_args__ = (CheckConstraint("amount > 0", name="ck_expense_positive"),)


class CattleSale(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "cattle_sales"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    cattle_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    sale_date: Mapped[date] = mapped_column(Date, nullable=False)
    buyer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    buyer_mobile: Mapped[str | None] = mapped_column(String(20))
    sale_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_status: Mapped[str] = mapped_column(String(20), default="paid", nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["cattle_id", "farm_id"], ["cattle.id", "cattle.farm_id"], ondelete="RESTRICT", name="fk_cattle_sale_same_farm"),
        UniqueConstraint("farm_id", "cattle_id", name="uq_cattle_single_sale"),
        CheckConstraint("sale_price > 0", name="ck_cattle_sale_positive"),
        CheckConstraint("payment_status IN ('paid', 'due', 'partial')", name="ck_cattle_sale_payment"),
    )


class MedicalRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medical_records"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    cattle_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    treatment_date: Mapped[date] = mapped_column(Date, nullable=False)
    disease_name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    treatment_details: Mapped[str | None] = mapped_column(Text)
    medicine_name: Mapped[str | None] = mapped_column(String(150))
    cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["cattle_id", "farm_id"], ["cattle.id", "cattle.farm_id"], ondelete="RESTRICT", name="fk_medical_cattle_same_farm"),
        CheckConstraint("cost >= 0", name="ck_medical_cost_nonnegative"),
    )


class Vaccination(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vaccinations"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    cattle_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    vaccine_name: Mapped[str] = mapped_column(String(150), nullable=False)
    vaccination_date: Mapped[date] = mapped_column(Date, nullable=False)
    next_due_date: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        ForeignKeyConstraint(["cattle_id", "farm_id"], ["cattle.id", "cattle.farm_id"], ondelete="RESTRICT", name="fk_vaccination_cattle_same_farm"),
        Index("ix_vaccination_due", "farm_id", "next_due_date"),
    )


class FeedType(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "feed_types"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="kg", nullable=False)
    __table_args__ = (
        UniqueConstraint("farm_id", "name", name="uq_feed_type_farm_name"),
        UniqueConstraint("id", "farm_id", name="uq_feed_id_farm"),
    )


class FeedPurchase(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "feed_purchases"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    feed_type_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["feed_type_id", "farm_id"], ["feed_types.id", "feed_types.farm_id"], ondelete="RESTRICT", name="fk_feed_purchase_same_farm"),
        CheckConstraint("quantity > 0 AND unit_price >= 0 AND total_cost >= 0", name="ck_feed_purchase_amounts"),
    )


class FeedConsumption(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "feed_consumptions"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    feed_type_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    consumption_date: Mapped[date] = mapped_column(Date, nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["feed_type_id", "farm_id"], ["feed_types.id", "feed_types.farm_id"], ondelete="RESTRICT", name="fk_feed_consumption_same_farm"),
        CheckConstraint("quantity > 0", name="ck_feed_consumption_positive"),
    )


class Staff(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "staff"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    mobile: Mapped[str] = mapped_column(String(20), nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    monthly_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    salary_payments = relationship("SalaryPayment", back_populates="staff")
    __table_args__ = (
        UniqueConstraint("farm_id", "mobile", name="uq_staff_farm_mobile"),
        UniqueConstraint("farm_id", "user_id", name="uq_staff_farm_user"),
        UniqueConstraint("id", "farm_id", name="uq_staff_id_farm"),
        CheckConstraint("monthly_salary >= 0", name="ck_staff_salary_nonnegative"),
    )


class SalaryPayment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "salary_payments"
    farm_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    staff_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    payment_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_month: Mapped[str] = mapped_column(String(7), nullable=False)
    staff = relationship("Staff", back_populates="salary_payments")
    __table_args__ = (
        ForeignKeyConstraint(["staff_id", "farm_id"], ["staff.id", "staff.farm_id"], ondelete="RESTRICT", name="fk_salary_staff_same_farm"),
        CheckConstraint("amount > 0", name="ck_salary_amount_positive"),
    )
