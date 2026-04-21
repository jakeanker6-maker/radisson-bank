from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str
    last_name: str
    phone: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    created_at: datetime
    preferences: Optional[dict] = None
    addresses: Optional[List[dict]] = None


class PreferencesUpdate(BaseModel):
    language: Optional[str] = None
    notifications: Optional[dict] = None


class AddressBase(BaseModel):
    label: str
    street: str
    city: str
    state: str
    zip: str
    is_primary: bool = False


class AddressCreate(AddressBase):
    pass


class AddressUpdate(BaseModel):
    label: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    is_primary: Optional[bool] = None


class ProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None


# Service Enrollment Models

class CheckingEnrollment(BaseModel):
    type: str
    initial_deposit: Optional[float] = None
    overdraft_protection: bool = False
    debit_card: bool = True


class SavingsEnrollment(BaseModel):
    type: str
    initial_deposit: float
    term_months: Optional[int] = None


class CreditCardEnrollment(BaseModel):
    type: str
    credit_limit_requested: Optional[float] = None
    authorized_user: Optional[str] = None


class PersonalLoanEnrollment(BaseModel):
    purpose: str
    amount: float
    term_months: int
    bank_account_id: Optional[str] = None


class AutoLoanEnrollment(BaseModel):
    vehicle_type: str
    vehicle_value: float
    down_payment: float
    term_months: int


class MortgageEnrollment(BaseModel):
    type: str
    property_type: str
    loan_amount: float
    property_value: float
    down_payment: float


class HELOCEnrollment(BaseModel):
    property_value: float
    existing_mortgage: bool
    credit_limit_requested: float