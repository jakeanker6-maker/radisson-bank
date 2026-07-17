from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr


class UserDocument(BaseModel):
    email: str
    password_hash: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    role: str = "user"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    preferences: dict = Field(
        default_factory=lambda: {
            "language": "en",
            "notifications": {"email": True, "sms": True}
        }
    )
    addresses: list = Field(default_factory=list)
    is_active: bool = True

    class Config:
        arbitrary_types_allowed = True


# Admin API Models

class AdminUserResponse(BaseModel):
    id: str
    email: str
    first_name: str
    last_name: str
    phone: Optional[str]
    role: str
    created_at: datetime
    is_active: bool
    enrolled_services: dict = {}


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str
    last_name: str
    phone: Optional[str] = None
    role: str = "user"


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class BalanceUpdate(BaseModel):
    new_balance: float


class SessionDocument(BaseModel):
    session_id: str
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    ip_address: str
    user_agent: str

    class Config:
        arbitrary_types_allowed = True


# Enrolled Service Schemas

class EnrolledChecking(BaseModel):
    id: str
    type: str
    account_number: str
    status: str
    opened_date: datetime
    balance: float = 0.0
    features: dict = {}

    class Config:
        arbitrary_types_allowed = True


class EnrolledSavings(BaseModel):
    id: str
    type: str
    account_number: str
    status: str
    opened_date: datetime
    balance: float = 0.0
    apy: Optional[float] = None

    class Config:
        arbitrary_types_allowed = True


class EnrolledCreditCard(BaseModel):
    id: str
    type: str
    card_number: str
    status: str
    opened_date: datetime
    balance: float = 0.0
    credit_limit: float
    apr: Optional[float] = None

    class Config:
        arbitrary_types_allowed = True


class EnrolledLoan(BaseModel):
    id: str
    type: str
    status: str
    opened_date: datetime
    original_amount: float
    current_balance: float
    monthly_payment: float
    apr: float
    term_months: int

    class Config:
        arbitrary_types_allowed = True


class PendingApplication(BaseModel):
    id: str
    service_type: str
    product: str
    status: str
    submitted_date: datetime
    steps_completed: List[str]
    data: dict

    class Config:
        arbitrary_types_allowed = True


# Transaction Categories
TRANSACTION_CATEGORIES = [
    "income", "shopping", "groceries", "entertainment",
    "transfer", "bills", "dining", "travel", "other"
]

# Account Suites
ACCOUNT_SUITES = [
    "radisson-one",
    "radisson-confidence",
    "radisson-premier"
]

# Account Types
ACCOUNT_TYPES = [
    "checking", "savings", "credit-card", "loan", "mortgage"
]


class Transaction(BaseModel):
    """Transaction model for account transaction history."""
    id: str
    account_id: str  # Links to enrolled account's account_number
    date: datetime
    description: str
    amount: float  # Negative = debit, positive = credit
    category: str  # income, shopping, groceries, entertainment, transfer, bills, dining, travel, other
    merchant_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True


class EnrolledAccount(BaseModel):
    """Unified enrolled account model with suite support."""
    id: str
    suite_id: str  # "radisson-one", "radisson-confidence", "radisson-premier"
    account_type: str  # "checking", "savings", "credit-card", "loan", "mortgage"
    product_name: str  # "Radisson One Checking"
    account_number: str  # Unique 10-digit: RADxxxxxxxx
    status: str  # "active", "closing", "closed"
    balance: float = 0.0
    opened_date: datetime
    features: dict = Field(default_factory=dict)

    # For credit cards
    credit_limit: Optional[float] = None
    apr: Optional[float] = None

    # For loans
    original_amount: Optional[float] = None
    monthly_payment: Optional[float] = None
    term_months: Optional[int] = None

    class Config:
        arbitrary_types_allowed = True


# API Request/Response Models

class TransactionCreate(BaseModel):
    """Request model for creating a transaction."""
    account_id: str
    date: datetime
    description: str
    amount: float
    category: str
    merchant_name: Optional[str] = None


class TransactionResponse(BaseModel):
    """Response model for transaction data."""
    id: str
    account_id: str
    date: datetime
    description: str
    amount: float
    category: str
    merchant_name: Optional[str] = None
    created_at: datetime

    class Config:
        arbitrary_types_allowed = True


class EnrolledAccountCreate(BaseModel):
    """Request model for creating an enrolled account."""
    suite_id: str
    account_type: str
    product_name: str
    account_number: str
    status: str
    balance: float = 0.0
    opened_date: datetime
    features: dict = Field(default_factory=dict)
    credit_limit: Optional[float] = None
    apr: Optional[float] = None
    original_amount: Optional[float] = None
    monthly_payment: Optional[float] = None
    term_months: Optional[int] = None


class EnrolledAccountResponse(BaseModel):
    """Response model for enrolled account data."""
    id: str
    suite_id: str
    account_type: str
    product_name: str
    account_number: str
    status: str
    balance: float
    opened_date: datetime
    features: dict
    credit_limit: Optional[float] = None
    apr: Optional[float] = None
    original_amount: Optional[float] = None
    monthly_payment: Optional[float] = None
    term_months: Optional[int] = None

    class Config:
        arbitrary_types_allowed = True


# Wire Transfer Schemas
class WireTransferCreate(BaseModel):
    from_account_id: str = "ADMIN-TREASURY"
    to_account_id: str
    amount: float = Field(..., gt=0)
    description: Optional[str] = None
    reference_number: Optional[str] = None
    category: str = "transfer"
    merchant_name: Optional[str] = None

class WireTransferUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None
    status: Optional[str] = None

class WireTransferResponse(BaseModel):
    id: str
    transfer_id: str
    type: str  # "credit" or "debit"
    source: str  # "admin" or "client"
    from_account_id: str
    to_account_id: str
    amount: float
    description: Optional[str]
    admin_id: str
    user_id: str
    status: str
    created_at: str
    updated_at: str

    class Config:
        arbitrary_types_allowed = True

# Notification Schemas
class NotificationCreate(BaseModel):
    title: str
    message: str
    type: str = "info"  # info, warning, alert
    recipient_id: Optional[str] = None  # None = broadcast
    is_broadcast: bool = False

class NotificationUpdate(BaseModel):
    title: Optional[str] = None
    message: Optional[str] = None
    type: Optional[str] = None

class NotificationResponse(BaseModel):
    id: str
    title: str
    message: str
    type: str
    recipient_id: Optional[str]
    is_broadcast: bool
    admin_id: str
    read: bool
    created_at: str

    class Config:
        arbitrary_types_allowed = True

# Modify Balance
class ModifyBalanceRequest(BaseModel):
    account_id: str
    new_balance: float
    reason: Optional[str] = None
    reference_number: Optional[str] = None
    category: str = "transfer"
    merchant_name: Optional[str] = None