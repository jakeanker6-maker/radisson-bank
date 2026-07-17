# User Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the full user dashboard with transfers, loans, credit cards, and payments tabs, all fully integrated with the backend.

**Architecture:** Modular approach — each sidebar item is its own route/template. Two new API routers (`transfers.py`, `payments.py`) handle transfer and payment operations. Eight new Jinja2 templates extend `dashboard_base.html`. Sidebar navigation restructured with collapsible groups. CSS and JS extended for new components.

**Tech Stack:** FastAPI, Jinja2, MongoDB (motor), Python 3, vanilla JS, Chart.js (existing), existing `-truist` CSS class system.

**Spec:** `docs/superpowers/specs/2026-07-15-user-dashboard-design.md`

---

## File Map

### Files to Create
| File | Purpose |
|------|---------|
| `backend/routers/transfers.py` | Domestic + foreign transfer API endpoints |
| `backend/routers/payments.py` | Bill payment, Zelle, CashApp API endpoints |
| `backend/templates/dashboard/transfers/domestic.html` | Domestic transfer form page |
| `backend/templates/dashboard/transfers/foreign.html` | Foreign transfer form page |
| `backend/templates/dashboard/loans/request.html` | Loan request page with product cards |
| `backend/templates/dashboard/loans/track.html` | Track active loans and pending applications |
| `backend/templates/dashboard/credit-cards.html` | Enrolled cards + product catalog |
| `backend/templates/dashboard/payments/bills.html` | Bill payment interface |
| `backend/templates/dashboard/payments/zelle.html` | Zelle informational page |
| `backend/templates/dashboard/payments/cashapp.html` | CashApp informational page |

### Files to Modify
| File | Changes |
|------|---------|
| `backend/main.py:50-58` | Register new routers (transfers, payments) |
| `backend/template_views.py` | Add 8 new route handlers |
| `backend/templates/sidebar_nav.html` | Restructure with collapsible groups |
| `backend/static/dashboard.css` | Add styles for new components |
| `backend/static/dashboard.js` | Add JS for sidebar, modals, API calls |

---

## Task 1: Create Transfers Router

**Files:**
- Create: `backend/routers/transfers.py`

- [ ] **Step 1: Create the transfers router file with domestic transfer endpoint**

```python
# backend/routers/transfers.py
from fastapi import APIRouter, HTTPException, Request
from datetime import datetime, timezone
from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional
import secrets

from database import db

router = APIRouter(prefix="/api/transfers", tags=["transfers"])


async def get_current_user_id(request: Request) -> str:
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    session = await db.db.sessions.find_one({
        "session_id": session_id,
        "expires_at": {"$gt": datetime.now(timezone.utc)}
    })
    if not session:
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    return session["user_id"]


def generate_transfer_id() -> str:
    return "TXF-" + secrets.token_hex(8).upper()


class DomesticTransferRequest(BaseModel):
    from_account_id: str
    to_routing_number: str = Field(..., min_length=9, max_length=9)
    to_account_number: str = Field(..., min_length=1)
    to_holder_name: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    description: Optional[str] = None


class ForeignTransferRequest(BaseModel):
    from_account_id: str
    recipient_name: str = Field(..., min_length=1)
    recipient_bank_name: str = Field(..., min_length=1)
    swift_code: str = Field(..., min_length=8, max_length=11)
    iban: str = Field(..., min_length=5, max_length=34)
    recipient_address: dict
    amount: float = Field(..., gt=0)
    currency: str = "USD"
    purpose: str = Field(..., min_length=1)
    description: Optional[str] = None


@router.post("/domestic")
async def create_domestic_transfer(transfer: DomesticTransferRequest, request: Request):
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    enrolled_services = user.get("enrolled_services", {})

    # Find source account
    source_account = None
    source_type = None
    for service_type in ["checking", "savings"]:
        for account in enrolled_services.get(service_type, []):
            if account.get("id") == transfer.from_account_id:
                source_account = account
                source_type = service_type
                break
        if source_account:
            break

    if not source_account:
        raise HTTPException(status_code=404, detail="Source account not found")

    current_balance = source_account.get("balance", 0)
    if current_balance < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    now = datetime.now(timezone.utc)
    transfer_id = generate_transfer_id()

    # Deduct from source
    service_array = f"enrolled_services.{source_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": transfer.from_account_id},
        {"$set": {f"{service_array}.$.balance": current_balance - transfer.amount}}
    )

    # Create transfer record
    transfer_doc = {
        "transfer_id": transfer_id,
        "user_id": user_id,
        "from_account_id": transfer.from_account_id,
        "to_routing_number": transfer.to_routing_number,
        "to_account_number": transfer.to_account_number,
        "to_holder_name": transfer.to_holder_name,
        "amount": transfer.amount,
        "description": transfer.description or "",
        "status": "completed",
        "created_at": now
    }
    await db.db.domestic_transfers.insert_one(transfer_doc)

    # Create transaction record
    tx_doc = {
        "id": str(ObjectId()),
        "user_id": user_id,
        "account_id": transfer.from_account_id,
        "date": now,
        "description": f"Transfer to {transfer.to_holder_name}",
        "amount": -transfer.amount,
        "category": "transfer",
        "merchant_name": "Domestic Transfer",
        "created_at": now
    }
    await db.db.transactions.insert_one(tx_doc)

    return {
        "message": "Transfer successful",
        "transfer_id": transfer_id,
        "amount": transfer.amount,
        "new_balance": current_balance - transfer.amount
    }


@router.post("/foreign")
async def create_foreign_transfer(transfer: ForeignTransferRequest, request: Request):
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    enrolled_services = user.get("enrolled_services", {})

    # Find source account
    source_account = None
    source_type = None
    for service_type in ["checking", "savings"]:
        for account in enrolled_services.get(service_type, []):
            if account.get("id") == transfer.from_account_id:
                source_account = account
                source_type = service_type
                break
        if source_account:
            break

    if not source_account:
        raise HTTPException(status_code=404, detail="Source account not found")

    fee = 35.00
    total_debit = transfer.amount + fee
    current_balance = source_account.get("balance", 0)
    if current_balance < total_debit:
        raise HTTPException(status_code=400, detail=f"Insufficient balance. Amount: ${transfer.amount:.2f} + Fee: ${fee:.2f} = ${total_debit:.2f} required")

    now = datetime.now(timezone.utc)
    transfer_id = generate_transfer_id()

    # Deduct from source
    service_array = f"enrolled_services.{source_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": transfer.from_account_id},
        {"$set": {f"{service_array}.$.balance": current_balance - total_debit}}
    )

    # Create transfer record
    transfer_doc = {
        "transfer_id": transfer_id,
        "user_id": user_id,
        "from_account_id": transfer.from_account_id,
        "recipient_name": transfer.recipient_name,
        "recipient_bank_name": transfer.recipient_bank_name,
        "swift_code": transfer.swift_code,
        "iban": transfer.iban,
        "recipient_address": transfer.recipient_address,
        "amount": transfer.amount,
        "currency": transfer.currency,
        "fee": fee,
        "purpose": transfer.purpose,
        "description": transfer.description or "",
        "status": "processing",
        "created_at": now
    }
    await db.db.foreign_transfers.insert_one(transfer_doc)

    # Create transaction record
    tx_doc = {
        "id": str(ObjectId()),
        "user_id": user_id,
        "account_id": transfer.from_account_id,
        "date": now,
        "description": f"Wire transfer to {transfer.recipient_name}",
        "amount": -total_debit,
        "category": "transfer",
        "merchant_name": "Foreign Wire Transfer",
        "created_at": now
    }
    await db.db.transactions.insert_one(tx_doc)

    return {
        "message": "Wire transfer submitted",
        "transfer_id": transfer_id,
        "amount": transfer.amount,
        "fee": fee,
        "total_debit": total_debit,
        "new_balance": current_balance - total_debit
    }


@router.get("/domestic/history")
async def get_domestic_transfer_history(request: Request):
    user_id = await get_current_user_id(request)
    transfers = await db.db.domestic_transfers.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(50).to_list(length=50)

    for t in transfers:
        if isinstance(t.get("created_at"), datetime):
            t["created_at"] = t["created_at"].isoformat()

    return {"transfers": transfers}


@router.get("/foreign/history")
async def get_foreign_transfer_history(request: Request):
    user_id = await get_current_user_id(request)
    transfers = await db.db.foreign_transfers.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(50).to_list(length=50)

    for t in transfers:
        if isinstance(t.get("created_at"), datetime):
            t["created_at"] = t["created_at"].isoformat()

    return {"transfers": transfers}
```

- [ ] **Step 2: Verify router has no syntax errors**

Run: `cd /home/taliban/websites/radisson-bank/backend && python -c "from routers.transfers import router; print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add backend/routers/transfers.py
git commit -m "feat: add domestic and foreign transfer API router"
```

---

## Task 2: Create Payments Router

**Files:**
- Create: `backend/routers/payments.py`

- [ ] **Step 1: Create the payments router file**

```python
# backend/routers/payments.py
from fastapi import APIRouter, HTTPException, Request
from datetime import datetime, timezone
from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional
import secrets

from database import db

router = APIRouter(prefix="/api/payments", tags=["payments"])


async def get_current_user_id(request: Request) -> str:
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    session = await db.db.sessions.find_one({
        "session_id": session_id,
        "expires_at": {"$gt": datetime.now(timezone.utc)}
    })
    if not session:
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    return session["user_id"]


def generate_payment_id() -> str:
    return "BP-" + secrets.token_hex(8).upper()


class BillPaymentRequest(BaseModel):
    from_account_id: str
    biller_category: str
    biller_name: str
    amount: float = Field(..., gt=0)
    payment_date: Optional[str] = None


class ZelleConnectRequest(BaseModel):
    phone_or_email: str
    agree_terms: bool


class CashAppConnectRequest(BaseModel):
    cashtag: str
    contact: str
    agree_terms: bool


@router.post("/bill")
async def create_bill_payment(payment: BillPaymentRequest, request: Request):
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    enrolled_services = user.get("enrolled_services", {})

    # Find source account
    source_account = None
    source_type = None
    for service_type in ["checking", "savings"]:
        for account in enrolled_services.get(service_type, []):
            if account.get("id") == payment.from_account_id:
                source_account = account
                source_type = service_type
                break
        if source_account:
            break

    if not source_account:
        raise HTTPException(status_code=404, detail="Source account not found")

    current_balance = source_account.get("balance", 0)
    if current_balance < payment.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    now = datetime.now(timezone.utc)
    payment_id = generate_payment_id()

    # Deduct from source
    service_array = f"enrolled_services.{source_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": payment.from_account_id},
        {"$set": {f"{service_array}.$.balance": current_balance - payment.amount}}
    )

    # Create payment record
    payment_doc = {
        "payment_id": payment_id,
        "user_id": user_id,
        "from_account_id": payment.from_account_id,
        "biller_category": payment.biller_category,
        "biller_name": payment.biller_name,
        "amount": payment.amount,
        "payment_date": payment.payment_date or now.isoformat(),
        "status": "completed",
        "created_at": now
    }
    await db.db.bill_payments.insert_one(payment_doc)

    # Create transaction record
    tx_doc = {
        "id": str(ObjectId()),
        "user_id": user_id,
        "account_id": payment.from_account_id,
        "date": now,
        "description": f"Bill payment: {payment.biller_name}",
        "amount": -payment.amount,
        "category": "bills",
        "merchant_name": payment.biller_name,
        "created_at": now
    }
    await db.db.transactions.insert_one(tx_doc)

    return {
        "message": "Bill payment successful",
        "payment_id": payment_id,
        "amount": payment.amount,
        "new_balance": current_balance - payment.amount
    }


@router.get("/bill/history")
async def get_bill_payment_history(request: Request):
    user_id = await get_current_user_id(request)
    payments = await db.db.bill_payments.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(50).to_list(length=50)

    for p in payments:
        if isinstance(p.get("created_at"), datetime):
            p["created_at"] = p["created_at"].isoformat()

    return {"payments": payments}


@router.post("/zelle/connect")
async def connect_zelle(connect: ZelleConnectRequest, request: Request):
    user_id = await get_current_user_id(request)

    if not connect.agree_terms:
        raise HTTPException(status_code=400, detail="You must agree to the terms")

    now = datetime.now(timezone.utc)

    # Check if already connected
    existing = await db.db.connected_services.find_one({
        "user_id": user_id,
        "service_type": "zelle"
    })
    if existing:
        await db.db.connected_services.update_one(
            {"_id": existing["_id"]},
            {"$set": {"status": "active", "details": {"contact": connect.phone_or_email}}}
        )
    else:
        await db.db.connected_services.insert_one({
            "user_id": user_id,
            "service_type": "zelle",
            "status": "active",
            "connected_at": now,
            "details": {"contact": connect.phone_or_email}
        })

    return {"message": "Zelle account connected successfully", "status": "active"}


@router.get("/zelle/status")
async def get_zelle_status(request: Request):
    user_id = await get_current_user_id(request)
    service = await db.db.connected_services.find_one({
        "user_id": user_id,
        "service_type": "zelle"
    })
    return {
        "connected": service is not None and service.get("status") == "active",
        "contact": service.get("details", {}).get("contact") if service else None
    }


@router.post("/cashapp/connect")
async def connect_cashapp(connect: CashAppConnectRequest, request: Request):
    user_id = await get_current_user_id(request)

    if not connect.agree_terms:
        raise HTTPException(status_code=400, detail="You must agree to the terms")

    now = datetime.now(timezone.utc)

    # Check if already connected
    existing = await db.db.connected_services.find_one({
        "user_id": user_id,
        "service_type": "cashapp"
    })
    if existing:
        await db.db.connected_services.update_one(
            {"_id": existing["_id"]},
            {"$set": {"status": "active", "details": {"cashtag": connect.cashtag, "contact": connect.contact}}}
        )
    else:
        await db.db.connected_services.insert_one({
            "user_id": user_id,
            "service_type": "cashapp",
            "status": "active",
            "connected_at": now,
            "details": {"cashtag": connect.cashtag, "contact": connect.contact}
        })

    return {"message": "CashApp account connected successfully", "status": "active"}


@router.get("/cashapp/status")
async def get_cashapp_status(request: Request):
    user_id = await get_current_user_id(request)
    service = await db.db.connected_services.find_one({
        "user_id": user_id,
        "service_type": "cashapp"
    })
    return {
        "connected": service is not None and service.get("status") == "active",
        "cashtag": service.get("details", {}).get("cashtag") if service else None
    }
```

- [ ] **Step 2: Verify router has no syntax errors**

Run: `cd /home/taliban/websites/radisson-bank/backend && python -c "from routers.payments import router; print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add backend/routers/payments.py
git commit -m "feat: add bill payment, Zelle, and CashApp API router"
```

---

## Task 3: Register New Routers in main.py

**Files:**
- Modify: `backend/main.py:18-24` (imports) and `backend/main.py:50-58` (router includes)

- [ ] **Step 1: Add imports for new routers**

In `backend/main.py`, add after line 24 (`from routers.admin import router as admin_router`):

```python
from routers.transfers import router as transfers_router
from routers.payments import router as payments_router
```

- [ ] **Step 2: Include new routers**

In `backend/main.py`, add after line 58 (`app.include_router(admin_router, tags=["admin"])`):

```python
app.include_router(transfers_router, tags=["transfers"])
app.include_router(payments_router, tags=["payments"])
```

- [ ] **Step 3: Verify app starts without errors**

Run: `cd /home/taliban/websites/radisson-bank/backend && python -c "from main import app; print('OK')"`
Expected: `OK`

- [ ] **Step 4: Commit**

```bash
git add backend/main.py
git commit -m "feat: register transfers and payments routers"
```

---

## Task 4: Add Template View Routes

**Files:**
- Modify: `backend/template_views.py` (add 8 new route handlers before admin section)

- [ ] **Step 1: Add import for get_mock_user_data and new route handlers**

In `backend/template_views.py`, add after line 262 (end of `dashboard_transactions` function) and before line 265 (`# ==================== Admin Routes ====================`):

```python

# ==================== Transfers Routes ====================

@router.get("/dashboard/transfers/domestic", response_class=HTMLResponse)
async def dashboard_transfers_domestic(request: Request):
    """Serve the domestic transfer view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/transfers/domestic.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "transfers",
        "title": "Domestic Transfer",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/transfers/foreign", response_class=HTMLResponse)
async def dashboard_transfers_foreign(request: Request):
    """Serve the foreign transfer view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/transfers/foreign.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "transfers",
        "title": "Foreign Transfer",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


# ==================== Loans Routes ====================

@router.get("/dashboard/loans/request", response_class=HTMLResponse)
async def dashboard_loans_request(request: Request):
    """Serve the loan request view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/loans/request.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "loans",
        "title": "Request Loan",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/loans/track", response_class=HTMLResponse)
async def dashboard_loans_track(request: Request):
    """Serve the loan tracking view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/loans/track.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "loans",
        "title": "Track Loans",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


# ==================== Credit Cards Route ====================

@router.get("/dashboard/credit-cards", response_class=HTMLResponse)
async def dashboard_credit_cards(request: Request):
    """Serve the credit cards view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/credit-cards.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "credit-cards",
        "title": "Credit Cards",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


# ==================== Payments Routes ====================

@router.get("/dashboard/payments/bills", response_class=HTMLResponse)
async def dashboard_payments_bills(request: Request):
    """Serve the bill payment view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/payments/bills.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "payments",
        "title": "Pay Bills",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/payments/zelle", response_class=HTMLResponse)
async def dashboard_payments_zelle(request: Request):
    """Serve the Zelle informational view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/payments/zelle.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "payments",
        "title": "Zelle",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/payments/cashapp", response_class=HTMLResponse)
async def dashboard_payments_cashapp(request: Request):
    """Serve the CashApp informational view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/payments/cashapp.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "payments",
        "title": "CashApp",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })

```

- [ ] **Step 2: Verify template_views has no syntax errors**

Run: `cd /home/taliban/websites/radisson-bank/backend && python -c "from template_views import router; print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add backend/template_views.py
git commit -m "feat: add template view routes for transfers, loans, credit cards, payments"
```

---

## Task 5: Restructure Sidebar Navigation

**Files:**
- Modify: `backend/templates/sidebar_nav.html`

- [ ] **Step 1: Replace entire sidebar_nav.html content**

Replace the entire content of `backend/templates/sidebar_nav.html` with:

```html
{% set category_map = {'checking': 'checking', 'savings': 'savings', 'credit-cards': 'credit-cards', 'mortgage': 'mortgage', 'loans': 'loans', 'business': 'small-business', 'support': 'support', 'personal': 'checking', 'personal banking': 'checking', 'business banking': 'small-business', 'bills': 'bills', 'lifestyle': 'lifestyle', 'home': 'home', 'my-services': 'my-services', 'my-accounts': 'my-accounts', 'transactions': 'transactions', 'transfers': 'transfers', 'credit-cards': 'credit-cards', 'payments': 'payments'} %}

<!-- Overview - always shown -->
<div class="-truistnav-category {% if active_view == 'home' %}active{% endif %}">
    <a href="/dashboard/home" class="-truistcategory-link {% if active_view == 'home' %}active{% endif %}">
        <svg viewBox="0 0 24 24" width="18" height="18"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 22V12h6v10" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        <span class="-truistcategory-name">Overview</span>
    </a>
</div>

<div class="-truistnav-category {% if active_view == 'my-accounts' %}active{% endif %}">
    <a href="/my-accounts" class="-truistcategory-link {% if active_view == 'my-accounts' %}active{% endif %}">
        <svg viewBox="0 0 24 24" width="18" height="18"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 10h18" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        <span class="-truistcategory-name">My Accounts</span>
    </a>
</div>

<div class="-truistnav-category {% if active_view == 'transactions' %}active{% endif %}">
    <a href="/dashboard/transactions" class="-truistcategory-link {% if active_view == 'transactions' %}active{% endif %}">
        <svg viewBox="0 0 24 24" width="18" height="18"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        <span class="-truistcategory-name">Transactions</span>
    </a>
</div>

<!-- Transfers Group -->
<div class="-truistnav-group {% if active_view == 'transfers' %}active{% endif %}">
    <button class="-truistnav-group-toggle {% if active_view == 'transfers' %}active{% endif %}" onclick="toggleNavGroup(this)">
        <div class="-truistgroup-header">
            <svg viewBox="0 0 24 24" width="18" height="18"><path d="M17 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 11V9a4 4 0 0 1 4-4h14" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 23l-4-4 4-4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M21 13v2a4 4 0 0 1-4 4H3" fill="none" stroke="currentColor" stroke-width="2"/></svg>
            <span class="-truistgroup-name">Transfers</span>
        </div>
        <svg class="-truistgroup-chevron" viewBox="0 0 24 24" width="14" height="14"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
    </button>
    <div class="-truistnav-group-items {% if active_view == 'transfers' %}expanded{% endif %}">
        <a href="/dashboard/transfers/domestic" class="-truistnav-link {% if request.url.path == '/dashboard/transfers/domestic' %}active{% endif %}">Domestic Transfer</a>
        <a href="/dashboard/transfers/foreign" class="-truistnav-link {% if request.url.path == '/dashboard/transfers/foreign' %}active{% endif %}">Foreign Transfer</a>
    </div>
</div>

<!-- Loans Group -->
<div class="-truistnav-group {% if active_view == 'loans' %}active{% endif %}">
    <button class="-truistnav-group-toggle {% if active_view == 'loans' %}active{% endif %}" onclick="toggleNavGroup(this)">
        <div class="-truistgroup-header">
            <svg viewBox="0 0 24 24" width="18" height="18"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M14 2v6h6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
            <span class="-truistgroup-name">Loans</span>
        </div>
        <svg class="-truistgroup-chevron" viewBox="0 0 24 24" width="14" height="14"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
    </button>
    <div class="-truistnav-group-items {% if active_view == 'loans' %}expanded{% endif %}">
        <a href="/dashboard/loans/request" class="-truistnav-link {% if request.url.path == '/dashboard/loans/request' %}active{% endif %}">Request Loan</a>
        <a href="/dashboard/loans/track" class="-truistnav-link {% if request.url.path == '/dashboard/loans/track' %}active{% endif %}">Track Loans</a>
    </div>
</div>

<!-- Credit Cards - standalone -->
<div class="-truistnav-category {% if active_view == 'credit-cards' %}active{% endif %}">
    <a href="/dashboard/credit-cards" class="-truistcategory-link {% if active_view == 'credit-cards' %}active{% endif %}">
        <svg viewBox="0 0 24 24" width="18" height="18"><rect x="2" y="5" width="20" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2 10h20" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        <span class="-truistcategory-name">Credit Cards</span>
    </a>
</div>

<!-- Payments Group -->
<div class="-truistnav-group {% if active_view == 'payments' %}active{% endif %}">
    <button class="-truistnav-group-toggle {% if active_view == 'payments' %}active{% endif %}" onclick="toggleNavGroup(this)">
        <div class="-truistgroup-header">
            <svg viewBox="0 0 24 24" width="18" height="18"><rect x="1" y="4" width="22" height="16" rx="2" ry="2" fill="none" stroke="currentColor" stroke-width="2"/><line x1="1" y1="10" x2="23" y2="10" stroke="currentColor" stroke-width="2"/></svg>
            <span class="-truistgroup-name">Payments</span>
        </div>
        <svg class="-truistgroup-chevron" viewBox="0 0 24 24" width="14" height="14"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
    </button>
    <div class="-truistnav-group-items {% if active_view == 'payments' %}expanded{% endif %}">
        <a href="/dashboard/payments/bills" class="-truistnav-link {% if request.url.path == '/dashboard/payments/bills' %}active{% endif %}">Pay Bills</a>
        <a href="/dashboard/payments/zelle" class="-truistnav-link {% if request.url.path == '/dashboard/payments/zelle' %}active{% endif %}">Zelle</a>
        <a href="/dashboard/payments/cashapp" class="-truistnav-link {% if request.url.path == '/dashboard/payments/cashapp' %}active{% endif %}">CashApp</a>
    </div>
</div>

<!-- Lifestyle - standalone -->
<div class="-truistnav-category {% if active_view == 'lifestyle' %}active{% endif %}">
    <a href="/dashboard/lifestyle" class="-truistcategory-link {% if active_view == 'lifestyle' %}active{% endif %}">
        <svg viewBox="0 0 24 24" width="18" height="18"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2a10 10 0 0 1 0 20" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        <span class="-truistcategory-name">Lifestyle</span>
    </a>
</div>

<!-- Support - standalone -->
<div class="-truistnav-category {% if active_view == 'support' %}active{% endif %}">
    <a href="/dashboard/support" class="-truistcategory-link {% if active_view == 'support' %}active{% endif %}">
        <svg viewBox="0 0 24 24" width="18" height="18"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 9a3 3 0 1 1 2.5 2.24c-.75.37-1.25 1.01-1.25 1.76v1h2v-.75c0-.5.25-.95.75-1.25A2.5 2.5 0 0 0 14 9c0-1.38-1.12-2.5-2.5-2.5S9 7.62 9 9z" fill="currentColor"/></svg>
        <span class="-truistcategory-name">Support</span>
    </a>
</div>
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/sidebar_nav.html
git commit -m "feat: restructure sidebar with collapsible navigation groups"
```

---

## Task 6: Add Sidebar Group CSS Styles

**Files:**
- Modify: `backend/static/dashboard.css` (append new styles at end of file)

- [ ] **Step 1: Append CSS styles for new sidebar groups and all new page components**

Append the following CSS to the end of `backend/static/dashboard.css`:

```css
/* ==================== Sidebar Navigation Groups ==================== */

.-truistnav-group {
    margin-bottom: 2px;
}

.-truistnav-group-toggle {
    display: flex;
    align-items: center;
    justify-content: space-between;
    width: 100%;
    padding: 10px 16px;
    background: none;
    border: none;
    cursor: pointer;
    color: #374151;
    font-size: 14px;
    font-family: inherit;
    text-align: left;
    transition: all 0.2s ease;
    border-radius: 6px;
}

.-truistnav-group-toggle:hover {
    background: #f3f4f6;
}

.-truistnav-group-toggle.active {
    background: #ede9fe;
    color: #6d28d9;
}

.-truistgroup-header {
    display: flex;
    align-items: center;
    gap: 10px;
}

.-truistgroup-name {
    font-weight: 500;
}

.-truistgroup-chevron {
    transition: transform 0.2s ease;
    flex-shrink: 0;
}

.-truistnav-group-toggle.active .-truistgroup-chevron {
    transform: rotate(180deg);
}

.-truistnav-group-items {
    max-height: 0;
    overflow: hidden;
    transition: max-height 0.3s ease;
    padding-left: 28px;
}

.-truistnav-group-items.expanded {
    max-height: 200px;
}

.-truistnav-link {
    display: block;
    padding: 8px 16px;
    color: #6b7280;
    text-decoration: none;
    font-size: 13px;
    border-radius: 4px;
    transition: all 0.15s ease;
}

.-truistnav-link:hover {
    background: #f3f4f6;
    color: #374151;
}

.-truistnav-link.active {
    background: #ede9fe;
    color: #6d28d9;
    font-weight: 500;
}

/* ==================== Transfer Form Styles ==================== */

.-truistform-card {
    background: white;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
    padding: 32px;
    max-width: 640px;
}

.-truistform-card h2 {
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 24px;
    color: #111827;
}

.-truistform-group {
    margin-bottom: 20px;
}

.-truistform-group label {
    display: block;
    font-size: 13px;
    font-weight: 500;
    color: #374151;
    margin-bottom: 6px;
}

.-truistform-group input,
.-truistform-group select,
.-truistform-group textarea {
    width: 100%;
    padding: 10px 14px;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 14px;
    font-family: inherit;
    transition: border-color 0.15s ease;
    box-sizing: border-box;
}

.-truistform-group input:focus,
.-truistform-group select:focus,
.-truistform-group textarea:focus {
    outline: none;
    border-color: #6d28d9;
    box-shadow: 0 0 0 3px rgba(109, 40, 217, 0.1);
}

.-truistform-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
}

.-truistform-hint {
    font-size: 12px;
    color: #9ca3af;
    margin-top: 4px;
}

.-truistform-actions {
    display: flex;
    gap: 12px;
    margin-top: 24px;
}

.-truistbtn-primary {
    padding: 10px 24px;
    background: #6d28d9;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.15s ease;
}

.-truistbtn-primary:hover {
    background: #5b21b6;
}

.-truistbtn-secondary {
    padding: 10px 24px;
    background: white;
    color: #374151;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s ease;
}

.-truistbtn-secondary:hover {
    background: #f9fafb;
    border-color: #9ca3af;
}

/* ==================== Transfer History Table ==================== */

.-truisthistory-section {
    margin-top: 32px;
}

.-truisthistory-section h3 {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 16px;
    color: #111827;
}

.-truisthistory-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}

.-truisthistory-table th {
    text-align: left;
    padding: 10px 12px;
    background: #f9fafb;
    color: #6b7280;
    font-weight: 500;
    border-bottom: 1px solid #e5e7eb;
}

.-truisthistory-table td {
    padding: 12px;
    border-bottom: 1px solid #f3f4f6;
    color: #374151;
}

.-truiststatus-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
}

.-truiststatus-completed {
    background: #d1fae5;
    color: #065f46;
}

.-truiststatus-processing {
    background: #fef3c7;
    color: #92400e;
}

.-truiststatus-pending {
    background: #dbeafe;
    color: #1e40af;
}

/* ==================== Loan Card Styles ==================== */

.-truistloan-products-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
    margin-bottom: 32px;
}

.-truistloan-product-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 24px;
    transition: box-shadow 0.15s ease;
}

.-truistloan-product-card:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.-truistloan-product-card h3 {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 12px;
    color: #111827;
}

.-truistloan-product-card p {
    font-size: 13px;
    color: #6b7280;
    margin-bottom: 16px;
    line-height: 1.5;
}

.-truistloan-stats {
    display: flex;
    gap: 16px;
    margin-bottom: 16px;
}

.-truistloan-stat {
    flex: 1;
}

.-truistloan-stat-label {
    font-size: 11px;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.-truistloan-stat-value {
    font-size: 14px;
    font-weight: 600;
    color: #111827;
}

/* ==================== Loan Track Styles ==================== */

.-truistactive-loans-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 20px;
    margin-bottom: 32px;
}

.-truistloan-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 24px;
}

.-truistloan-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
}

.-truistloan-card-header h3 {
    font-size: 16px;
    font-weight: 600;
    color: #111827;
}

.-truistloan-detail-row {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid #f3f4f6;
    font-size: 13px;
}

.-truistloan-detail-label {
    color: #6b7280;
}

.-truistloan-detail-value {
    font-weight: 500;
    color: #111827;
}

.-truistloan-progress {
    margin-top: 16px;
}

.-truistloan-progress-bar {
    height: 8px;
    background: #e5e7eb;
    border-radius: 4px;
    overflow: hidden;
    margin-top: 8px;
}

.-truistloan-progress-fill {
    height: 100%;
    background: #6d28d9;
    border-radius: 4px;
    transition: width 0.3s ease;
}

.-truistloan-progress-text {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #6b7280;
    margin-top: 4px;
}

/* ==================== Credit Card Styles ==================== */

.-truistcredit-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    margin-bottom: 32px;
}

.-truistcredit-card-item {
    background: linear-gradient(135deg, #6d28d9, #4c1d95);
    color: white;
    border-radius: 16px;
    padding: 24px;
    position: relative;
    overflow: hidden;
}

.-truistcredit-card-item::before {
    content: '';
    position: absolute;
    top: -30px;
    right: -30px;
    width: 120px;
    height: 120px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.1);
}

.-truistcredit-card-type {
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 4px;
}

.-truistcredit-card-number {
    font-size: 16px;
    letter-spacing: 2px;
    margin-bottom: 20px;
    opacity: 0.9;
}

.-truistcredit-card-details {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    font-size: 12px;
}

.-truistcredit-card-detail-label {
    opacity: 0.7;
}

.-truistcredit-card-detail-value {
    font-weight: 500;
}

.-truistutilization-bar {
    height: 6px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 3px;
    overflow: hidden;
    margin-top: 16px;
}

.-truistutilization-fill {
    height: 100%;
    border-radius: 3px;
    transition: width 0.3s ease;
}

.-truistutilization-low { background: #34d399; }
.-truistutilization-medium { background: #fbbf24; }
.-truistutilization-high { background: #f87171; }

/* ==================== Product Catalog Grid ==================== */

.-truistproduct-catalog-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 20px;
}

.-truistproduct-catalog-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 24px;
    transition: box-shadow 0.15s ease;
}

.-truistproduct-catalog-card:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.-truistproduct-catalog-card h3 {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 12px;
    color: #111827;
}

.-truistproduct-catalog-card .-truistproduct-feature {
    font-size: 13px;
    color: #6b7280;
    padding: 4px 0;
}

/* ==================== Zelle/CashApp Informational Page Styles ==================== */

.-truistinfo-hero {
    text-align: center;
    padding: 48px 32px;
    background: linear-gradient(135deg, #ede9fe, #ddd6fe);
    border-radius: 16px;
    margin-bottom: 32px;
}

.-truistinfo-hero h1 {
    font-size: 32px;
    font-weight: 700;
    color: #111827;
    margin-bottom: 12px;
}

.-truistinfo-hero p {
    font-size: 16px;
    color: #6b7280;
    max-width: 600px;
    margin: 0 auto 24px;
}

.-truistinfo-features {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 20px;
    margin-bottom: 32px;
}

.-truistinfo-feature-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
}

.-truistinfo-feature-icon {
    width: 48px;
    height: 48px;
    background: #ede9fe;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 16px;
    color: #6d28d9;
}

.-truistinfo-feature-card h3 {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 8px;
    color: #111827;
}

.-truistinfo-feature-card p {
    font-size: 13px;
    color: #6b7280;
    line-height: 1.5;
}

.-truistinfo-steps {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
    margin-bottom: 32px;
}

.-truistinfo-step {
    text-align: center;
    padding: 24px;
}

.-truistinfo-step-number {
    width: 36px;
    height: 36px;
    background: #6d28d9;
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 600;
    margin: 0 auto 12px;
}

.-truistinfo-step h4 {
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 6px;
    color: #111827;
}

.-truistinfo-step p {
    font-size: 13px;
    color: #6b7280;
}

.-truistfaq-section {
    margin-bottom: 32px;
}

.-truistfaq-section h2 {
    font-size: 22px;
    font-weight: 600;
    margin-bottom: 20px;
    color: #111827;
}

.-truistfaq-item {
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-bottom: 8px;
    overflow: hidden;
}

.-truistfaq-question {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    background: white;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    color: #111827;
    border: none;
    width: 100%;
    text-align: left;
}

.-truistfaq-question:hover {
    background: #f9fafb;
}

.-truistfaq-answer {
    padding: 0 20px 16px;
    font-size: 13px;
    color: #6b7280;
    line-height: 1.6;
    display: none;
}

.-truistfaq-answer.show {
    display: block;
}

.-truistconnect-btn {
    display: inline-block;
    padding: 14px 32px;
    background: #6d28d9;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s ease;
    text-decoration: none;
}

.-truistconnect-btn:hover {
    background: #5b21b6;
}

/* ==================== Connect Modal Styles ==================== */

.-truistconnect-modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.-truistconnect-modal-content {
    background: white;
    border-radius: 16px;
    padding: 32px;
    max-width: 440px;
    width: 90%;
    position: relative;
}

.-truistconnect-modal-content h2 {
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 20px;
    color: #111827;
}

.-truistcheckbox-group {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    margin-top: 16px;
}

.-truistcheckbox-group input[type="checkbox"] {
    width: auto;
    margin-top: 2px;
}

.-truistcheckbox-group label {
    font-size: 13px;
    color: #6b7280;
}

/* ==================== Bill Payment Styles ==================== */

.-truistbill-category-section {
    margin-bottom: 28px;
}

.-truistbill-category-section h2 {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 12px;
    color: #111827;
}

.-truistbill-item-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 16px;
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-bottom: 8px;
}

.-truistbill-item-name {
    font-size: 14px;
    color: #374151;
}

.-truistbill-pay-btn {
    padding: 6px 16px;
    background: #6d28d9;
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.15s ease;
}

.-truistbill-pay-btn:hover {
    background: #5b21b6;
}
```

- [ ] **Step 2: Commit**

```bash
git add backend/static/dashboard.css
git commit -m "feat: add CSS styles for sidebar groups, forms, transfers, loans, credit cards, payments"
```

---

## Task 7: Add JavaScript for Sidebar Toggle and Modals

**Files:**
- Modify: `backend/static/dashboard.js` (append at end of file)

- [ ] **Step 1: Append JS functions at end of dashboard.js**

```javascript
// ==================== Sidebar Navigation Group Toggle ====================

function toggleNavGroup(button) {
    var group = button.closest('.-truistnav-group');
    var items = group.querySelector('.-truistnav-group-items');
    var isActive = button.classList.contains('active');

    if (isActive) {
        button.classList.remove('active');
        items.classList.remove('expanded');
    } else {
        button.classList.add('active');
        items.classList.add('expanded');
    }
}

// Auto-expand active groups on page load
document.addEventListener('DOMContentLoaded', function() {
    var activeGroups = document.querySelectorAll('.-truistnav-group-toggle.active');
    activeGroups.forEach(function(btn) {
        var items = btn.closest('.-truistnav-group').querySelector('.-truistnav-group-items');
        if (items) items.classList.add('expanded');
    });
});

// ==================== FAQ Accordion ====================

function toggleFaq(button) {
    var answer = button.nextElementSibling;
    var isOpen = answer.classList.contains('show');

    if (isOpen) {
        answer.classList.remove('show');
    } else {
        answer.classList.add('show');
    }
}

// ==================== Generic Modal Functions ====================

function openModal(modalId) {
    var modal = document.getElementById(modalId);
    if (modal) modal.style.display = 'flex';
}

function closeModalById(modalId) {
    var modal = document.getElementById(modalId);
    if (modal) modal.style.display = 'none';
}

function closeModal() {
    var modal = document.getElementById('-truistapply-modal');
    if (modal) modal.style.display = 'none';
}

// ==================== API Helper ====================

async function apiCall(url, method, data) {
    try {
        var options = {
            method: method,
            headers: { 'Content-Type': 'application/json' }
        };
        if (data) options.body = JSON.stringify(data);
        var response = await fetch(url, options);
        var result = await response.json();
        return { ok: response.ok, data: result };
    } catch (err) {
        return { ok: false, data: { detail: err.message } };
    }
}

// ==================== Transfer Form Submission ====================

async function submitDomesticTransfer(form) {
    var fromAccount = document.getElementById('domestic-from-account').value;
    var routingNumber = document.getElementById('domestic-routing-number').value;
    var accountNumber = document.getElementById('domestic-account-number').value;
    var holderName = document.getElementById('domestic-holder-name').value;
    var amount = parseFloat(document.getElementById('domestic-amount').value);
    var description = document.getElementById('domestic-description').value;

    if (!fromAccount || !routingNumber || !accountNumber || !holderName || !amount) {
        alert('Please fill in all required fields');
        return;
    }

    if (routingNumber.length !== 9) {
        alert('Routing number must be 9 digits');
        return;
    }

    if (amount <= 0) {
        alert('Amount must be greater than zero');
        return;
    }

    var result = await apiCall('/api/transfers/domestic', 'POST', {
        from_account_id: fromAccount,
        to_routing_number: routingNumber,
        to_account_number: accountNumber,
        to_holder_name: holderName,
        amount: amount,
        description: description
    });

    if (result.ok) {
        alert('Transfer successful! Transfer ID: ' + result.data.transfer_id);
        location.reload();
    } else {
        alert('Transfer failed: ' + (result.data.detail || 'Unknown error'));
    }
}

async function submitForeignTransfer(form) {
    var fromAccount = document.getElementById('foreign-from-account').value;
    var recipientName = document.getElementById('foreign-recipient-name').value;
    var bankName = document.getElementById('foreign-bank-name').value;
    var swiftCode = document.getElementById('foreign-swift-code').value;
    var iban = document.getElementById('foreign-iban').value;
    var street = document.getElementById('foreign-street').value;
    var city = document.getElementById('foreign-city').value;
    var country = document.getElementById('foreign-country').value;
    var postalCode = document.getElementById('foreign-postal-code').value;
    var amount = parseFloat(document.getElementById('foreign-amount').value);
    var currency = document.getElementById('foreign-currency').value;
    var purpose = document.getElementById('foreign-purpose').value;
    var description = document.getElementById('foreign-description').value;

    if (!fromAccount || !recipientName || !bankName || !swiftCode || !iban || !amount || !purpose) {
        alert('Please fill in all required fields');
        return;
    }

    if (swiftCode.length < 8 || swiftCode.length > 11) {
        alert('SWIFT code must be 8 or 11 characters');
        return;
    }

    if (amount <= 0) {
        alert('Amount must be greater than zero');
        return;
    }

    var result = await apiCall('/api/transfers/foreign', 'POST', {
        from_account_id: fromAccount,
        recipient_name: recipientName,
        recipient_bank_name: bankName,
        swift_code: swiftCode,
        iban: iban,
        recipient_address: { street: street, city: city, country: country, postal_code: postalCode },
        amount: amount,
        currency: currency,
        purpose: purpose,
        description: description
    });

    if (result.ok) {
        alert('Wire transfer submitted! Transfer ID: ' + result.data.transfer_id + '\nTotal debited: $' + result.data.total_debit.toFixed(2));
        location.reload();
    } else {
        alert('Transfer failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== Bill Payment Submission ====================

async function submitBillPayment(billerCategory, billerName) {
    var modal = document.getElementById('bill-pay-modal');
    var fromAccount = document.getElementById('bill-from-account').value;
    var amount = parseFloat(document.getElementById('bill-amount').value);

    if (!fromAccount || !amount || amount <= 0) {
        alert('Please select an account and enter a valid amount');
        return;
    }

    var result = await apiCall('/api/payments/bill', 'POST', {
        from_account_id: fromAccount,
        biller_category: billerCategory,
        biller_name: billerName,
        amount: amount
    });

    if (result.ok) {
        alert('Bill payment successful! Payment ID: ' + result.data.payment_id);
        modal.style.display = 'none';
        location.reload();
    } else {
        alert('Payment failed: ' + (result.data.detail || 'Unknown error'));
    }
}

function openBillPayModal(category, name) {
    document.getElementById('bill-pay-category').value = category;
    document.getElementById('bill-pay-name').value = name;
    document.getElementById('bill-pay-modal-title').textContent = 'Pay ' + name;
    document.getElementById('bill-amount').value = '';
    openModal('bill-pay-modal');
}

// ==================== Zelle Connect ====================

async function connectZelle() {
    var contact = document.getElementById('zelle-contact').value;
    var agree = document.getElementById('zelle-agree').checked;

    if (!contact) {
        alert('Please enter your phone number or email');
        return;
    }

    if (!agree) {
        alert('You must agree to the terms');
        return;
    }

    var result = await apiCall('/api/payments/zelle/connect', 'POST', {
        phone_or_email: contact,
        agree_terms: true
    });

    if (result.ok) {
        alert('Zelle connected successfully!');
        closeModalById('zelle-connect-modal');
        location.reload();
    } else {
        alert('Connection failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== CashApp Connect ====================

async function connectCashApp() {
    var cashtag = document.getElementById('cashapp-cashtag').value;
    var contact = document.getElementById('cashapp-contact').value;
    var agree = document.getElementById('cashapp-agree').checked;

    if (!cashtag || !contact) {
        alert('Please fill in all fields');
        return;
    }

    if (!agree) {
        alert('You must agree to the terms');
        return;
    }

    var result = await apiCall('/api/payments/cashapp/connect', 'POST', {
        cashtag: cashtag,
        contact: contact,
        agree_terms: true
    });

    if (result.ok) {
        alert('CashApp connected successfully!');
        closeModalById('cashapp-connect-modal');
        location.reload();
    } else {
        alert('Connection failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== Loan Request Modal ====================

function openLoanModal(loanType) {
    document.getElementById('loan-modal-title').textContent = 'Request ' + loanType;
    document.getElementById('loan-type-field').value = loanType;
    openModal('loan-request-modal');
}

async function submitLoanRequest() {
    var loanType = document.getElementById('loan-type-field').value;
    var purpose = document.getElementById('loan-purpose').value;
    var amount = parseFloat(document.getElementById('loan-amount').value);
    var term = parseInt(document.getElementById('loan-term').value);

    if (!amount || amount <= 0 || !term) {
        alert('Please fill in all required fields');
        return;
    }

    var endpoint = '/api/enroll/';
    var payload = {};

    if (loanType === 'Personal Loan') {
        endpoint += 'personal-loan';
        payload = { purpose: purpose, amount: amount, term_months: term };
    } else if (loanType === 'Auto Loan') {
        endpoint += 'auto-loan';
        payload = { vehicle_type: purpose, vehicle_value: amount, down_payment: 0, term_months: term };
    } else if (loanType === 'Mortgage') {
        endpoint += 'mortgage';
        payload = { type: purpose, property_type: 'single_family', loan_amount: amount, property_value: amount, down_payment: 0 };
    } else if (loanType === 'HELOC') {
        endpoint += 'heloc';
        payload = { property_value: amount, existing_mortgage: false, credit_limit_requested: amount };
    }

    var result = await apiCall(endpoint, 'POST', payload);

    if (result.ok) {
        alert('Loan application submitted! Application ID: ' + result.data.application_id);
        closeModalById('loan-request-modal');
        location.reload();
    } else {
        alert('Application failed: ' + (result.data.detail || 'Unknown error'));
    }
}
```

- [ ] **Step 2: Commit**

```bash
git add backend/static/dashboard.js
git commit -m "feat: add JavaScript for sidebar toggle, form submissions, and modals"
```

---

## Task 8: Create Domestic Transfer Template

**Files:**
- Create: `backend/templates/dashboard/transfers/domestic.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistview-header">
    <h1>Domestic Transfer</h1>
    <p class="-truistview-description">Send money to external bank accounts within the United States.</p>
</div>

<div class="-truistform-card">
    <h2>New Domestic Transfer</h2>

    <div class="-truistform-group">
        <label for="domestic-from-account">From Account</label>
        <select id="domestic-from-account">
            <option value="">Select account...</option>
            {% for account in accounts %}
            <option value="{{ account.id }}">{{ account.type }} ({{ account.accountNumber }}) - ${{ "{:,.2f}".format(account.balance) }}</option>
            {% endfor %}
        </select>
    </div>

    <div class="-truistform-group">
        <label for="domestic-holder-name">Account Holder Name</label>
        <input type="text" id="domestic-holder-name" placeholder="Full name on the account">
    </div>

    <div class="-truistform-row">
        <div class="-truistform-group">
            <label for="domestic-routing-number">Routing Number</label>
            <input type="text" id="domestic-routing-number" placeholder="9-digit routing number" maxlength="9">
            <div class="-truistform-hint">Found at the bottom left of a check</div>
        </div>
        <div class="-truistform-group">
            <label for="domestic-account-number">Account Number</label>
            <input type="text" id="domestic-account-number" placeholder="Account number">
        </div>
    </div>

    <div class="-truistform-row">
        <div class="-truistform-group">
            <label for="domestic-amount">Amount</label>
            <input type="number" id="domestic-amount" placeholder="$0.00" min="0.01" step="0.01">
        </div>
        <div class="-truistform-group">
            <label for="domestic-description">Description (Optional)</label>
            <input type="text" id="domestic-description" placeholder="What's this for?">
        </div>
    </div>

    <div class="-truistform-actions">
        <button class="-truistbtn-primary" onclick="submitDomesticTransfer()">Send Transfer</button>
        <button class="-truistbtn-secondary" onclick="history.back()">Cancel</button>
    </div>
</div>

<div class="-truisthistory-section">
    <h3>Recent Domestic Transfers</h3>
    <table class="-truisthistory-table">
        <thead>
            <tr>
                <th>Date</th>
                <th>Recipient</th>
                <th>Amount</th>
                <th>Status</th>
            </tr>
        </thead>
        <tbody id="domestic-transfer-history">
            <tr><td colspan="4" style="text-align:center;color:#9ca3af;padding:24px;">Loading...</td></tr>
        </tbody>
    </table>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
    var result = await apiCall('/api/transfers/domestic/history', 'GET');
    var tbody = document.getElementById('domestic-transfer-history');
    if (result.ok && result.data.transfers.length > 0) {
        tbody.innerHTML = result.data.transfers.map(function(t) {
            return '<tr><td>' + new Date(t.created_at).toLocaleDateString() + '</td><td>' + t.to_holder_name + '</td><td>$' + t.amount.toFixed(2) + '</td><td><span class="-truiststatus-badge -truiststatus-' + t.status + '">' + t.status + '</span></td></tr>';
        }).join('');
    } else {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#9ca3af;padding:24px;">No transfers yet</td></tr>';
    }
});
</script>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/transfers/domestic.html
git commit -m "feat: add domestic transfer template"
```

---

## Task 9: Create Foreign Transfer Template

**Files:**
- Create: `backend/templates/dashboard/transfers/foreign.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistview-header">
    <h1>Foreign Transfer</h1>
    <p class="-truistview-description">Send international wire transfers to banks worldwide. Fee: $35 per transfer.</p>
</div>

<div class="-truistform-card">
    <h2>New International Wire Transfer</h2>

    <div class="-truistform-group">
        <label for="foreign-from-account">From Account</label>
        <select id="foreign-from-account">
            <option value="">Select account...</option>
            {% for account in accounts %}
            <option value="{{ account.id }}">{{ account.type }} ({{ account.accountNumber }}) - ${{ "{:,.2f}".format(account.balance) }}</option>
            {% endfor %}
        </select>
    </div>

    <div class="-truistform-group">
        <label for="foreign-recipient-name">Recipient Full Name</label>
        <input type="text" id="foreign-recipient-name" placeholder="Legal name of recipient">
    </div>

    <div class="-truistform-row">
        <div class="-truistform-group">
            <label for="foreign-bank-name">Recipient Bank Name</label>
            <input type="text" id="foreign-bank-name" placeholder="Bank name">
        </div>
        <div class="-truistform-group">
            <label for="foreign-swift-code">SWIFT / BIC Code</label>
            <input type="text" id="foreign-swift-code" placeholder="8 or 11 characters" maxlength="11">
        </div>
    </div>

    <div class="-truistform-group">
        <label for="foreign-iban">IBAN (International Bank Account Number)</label>
        <input type="text" id="foreign-iban" placeholder="Up to 34 characters" maxlength="34">
    </div>

    <h3 style="margin-top:24px;margin-bottom:16px;font-size:15px;font-weight:600;">Recipient Address</h3>

    <div class="-truistform-group">
        <label for="foreign-street">Street Address</label>
        <input type="text" id="foreign-street" placeholder="Street address">
    </div>

    <div class="-truistform-row">
        <div class="-truistform-group">
            <label for="foreign-city">City</label>
            <input type="text" id="foreign-city" placeholder="City">
        </div>
        <div class="-truistform-group">
            <label for="foreign-country">Country</label>
            <input type="text" id="foreign-country" placeholder="Country">
        </div>
    </div>

    <div class="-truistform-group">
        <label for="foreign-postal-code">Postal Code</label>
        <input type="text" id="foreign-postal-code" placeholder="Postal code">
    </div>

    <div class="-truistform-row">
        <div class="-truistform-group">
            <label for="foreign-amount">Amount</label>
            <input type="number" id="foreign-amount" placeholder="$0.00" min="0.01" step="0.01">
        </div>
        <div class="-truistform-group">
            <label for="foreign-currency">Currency</label>
            <select id="foreign-currency">
                <option value="USD">USD - US Dollar</option>
                <option value="EUR">EUR - Euro</option>
                <option value="GBP">GBP - British Pound</option>
                <option value="CAD">CAD - Canadian Dollar</option>
                <option value="MXN">MXN - Mexican Peso</option>
                <option value="JPY">JPY - Japanese Yen</option>
            </select>
        </div>
    </div>

    <div class="-truistform-group">
        <label for="foreign-purpose">Purpose of Transfer</label>
        <select id="foreign-purpose">
            <option value="">Select purpose...</option>
            <option value="family_support">Family Support</option>
            <option value="education">Education</option>
            <option value="business">Business</option>
            <option value="investment">Investment</option>
            <option value="property">Property Purchase</option>
            <option value="other">Other</option>
        </select>
    </div>

    <div class="-truistform-group">
        <label for="foreign-description">Reference / Message (Optional)</label>
        <textarea id="foreign-description" rows="2" placeholder="Optional reference for recipient"></textarea>
    </div>

    <div class="-truistform-actions">
        <button class="-truistbtn-primary" onclick="submitForeignTransfer()">Submit Wire Transfer</button>
        <button class="-truistbtn-secondary" onclick="history.back()">Cancel</button>
    </div>
</div>

<div class="-truisthistory-section">
    <h3>Recent Foreign Transfers</h3>
    <table class="-truisthistory-table">
        <thead>
            <tr>
                <th>Date</th>
                <th>Recipient</th>
                <th>Bank</th>
                <th>Amount</th>
                <th>Fee</th>
                <th>Status</th>
            </tr>
        </thead>
        <tbody id="foreign-transfer-history">
            <tr><td colspan="6" style="text-align:center;color:#9ca3af;padding:24px;">Loading...</td></tr>
        </tbody>
    </table>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
    var result = await apiCall('/api/transfers/foreign/history', 'GET');
    var tbody = document.getElementById('foreign-transfer-history');
    if (result.ok && result.data.transfers.length > 0) {
        tbody.innerHTML = result.data.transfers.map(function(t) {
            return '<tr><td>' + new Date(t.created_at).toLocaleDateString() + '</td><td>' + t.recipient_name + '</td><td>' + t.recipient_bank_name + '</td><td>$' + t.amount.toFixed(2) + '</td><td>$' + t.fee.toFixed(2) + '</td><td><span class="-truiststatus-badge -truiststatus-' + t.status + '">' + t.status + '</span></td></tr>';
        }).join('');
    } else {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#9ca3af;padding:24px;">No transfers yet</td></tr>';
    }
});
</script>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/transfers/foreign.html
git commit -m "feat: add foreign transfer template"
```

---

## Task 10: Create Loan Request Template

**Files:**
- Create: `backend/templates/dashboard/loans/request.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistview-header">
    <h1>Request a Loan</h1>
    <p class="-truistview-description">Choose a loan product that fits your needs. Click "Make Request" to start your application.</p>
</div>

<div class="-truistloan-products-grid">
    <div class="-truistloan-product-card">
        <h3>Personal Loan</h3>
        <p>Get funding for home improvements, debt consolidation, major purchases, or unexpected expenses.</p>
        <div class="-truistloan-stats">
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">APR</div>
                <div class="-truistloan-stat-value">6.99%-18.99%</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Amount</div>
                <div class="-truistloan-stat-value">$2K-$50K</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Term</div>
                <div class="-truistloan-stat-value">12-60 mo</div>
            </div>
        </div>
        <button class="-truistbtn-primary" onclick="openLoanModal('Personal Loan')">Make Request</button>
    </div>

    <div class="-truistloan-product-card">
        <h3>Auto Loan</h3>
        <p>Finance your new or used vehicle with competitive rates and flexible terms.</p>
        <div class="-truistloan-stats">
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">APR</div>
                <div class="-truistloan-stat-value">4.99%-10.99%</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Amount</div>
                <div class="-truistloan-stat-value">$7.5K-$100K</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Term</div>
                <div class="-truistloan-stat-value">36-84 mo</div>
            </div>
        </div>
        <button class="-truistbtn-primary" onclick="openLoanModal('Auto Loan')">Make Request</button>
    </div>

    <div class="-truistloan-product-card">
        <h3>Mortgage</h3>
        <p>Finance your dream home with competitive rates and flexible options for first-time buyers.</p>
        <div class="-truistloan-stats">
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Rate</div>
                <div class="-truistloan-stat-value">6.875%</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Down Payment</div>
                <div class="-truistloan-stat-value">3%+</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Types</div>
                <div class="-truistloan-stat-value">Conv/FHA/VA</div>
            </div>
        </div>
        <button class="-truistbtn-primary" onclick="openLoanModal('Mortgage')">Make Request</button>
    </div>

    <div class="-truistloan-product-card">
        <h3>HELOC</h3>
        <p>Tap into your home equity with a revolving line of credit for major expenses.</p>
        <div class="-truistloan-stats">
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">APR</div>
                <div class="-truistloan-stat-value">7.50%</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Amount</div>
                <div class="-truistloan-stat-value">$10K-$250K</div>
            </div>
            <div class="-truistloan-stat">
                <div class="-truistloan-stat-label">Type</div>
                <div class="-truistloan-stat-value">Revolving</div>
            </div>
        </div>
        <button class="-truistbtn-primary" onclick="openLoanModal('HELOC')">Make Request</button>
    </div>
</div>

<!-- Loan Request Modal -->
<div id="loan-request-modal" class="-truistconnect-modal" style="display:none;">
    <div class="-truistconnect-modal-content" style="max-width:500px;">
        <span class="-truistclose" onclick="closeModalById('loan-request-modal')">&times;</span>
        <h2 id="loan-modal-title">Request Loan</h2>
        <input type="hidden" id="loan-type-field" value="">

        <div class="-truistform-group">
            <label for="loan-purpose">Purpose / Type</label>
            <select id="loan-purpose">
                <option value="debt_consolidation">Debt Consolidation</option>
                <option value="home_improvement">Home Improvement</option>
                <option value="major_purchase">Major Purchase</option>
                <option value="other">Other</option>
            </select>
        </div>

        <div class="-truistform-row">
            <div class="-truistform-group">
                <label for="loan-amount">Amount ($)</label>
                <input type="number" id="loan-amount" placeholder="10000" min="100" step="100">
            </div>
            <div class="-truistform-group">
                <label for="loan-term">Term (months)</label>
                <select id="loan-term">
                    <option value="12">12 months</option>
                    <option value="24">24 months</option>
                    <option value="36" selected>36 months</option>
                    <option value="48">48 months</option>
                    <option value="60">60 months</option>
                </select>
            </div>
        </div>

        <div class="-truistform-actions">
            <button class="-truistbtn-primary" onclick="submitLoanRequest()">Submit Application</button>
            <button class="-truistbtn-secondary" onclick="closeModalById('loan-request-modal')">Cancel</button>
        </div>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/loans/request.html
git commit -m "feat: add loan request template"
```

---

## Task 11: Create Loan Track Template

**Files:**
- Create: `backend/templates/dashboard/loans/track.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistview-header">
    <h1>Track Your Loans</h1>
    <p class="-truistview-description">View your active loans, payment schedules, and pending applications.</p>
</div>

<h2 style="font-size:18px;font-weight:600;margin-bottom:16px;">Active Loans</h2>
<div class="-truistactive-loans-grid" id="active-loans-grid">
    <p style="color:#9ca3af;">Loading...</p>
</div>

<h2 style="font-size:18px;font-weight:600;margin-bottom:16px;margin-top:32px;">Pending Applications</h2>
<div id="pending-applications">
    <p style="color:#9ca3af;">Loading...</p>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
    // Load active loans
    var servicesResult = await apiCall('/api/services/my-services', 'GET');
    var loansGrid = document.getElementById('active-loans-grid');

    if (servicesResult.ok) {
        var loans = servicesResult.data.loans || [];
        if (loans.length === 0) {
            loansGrid.innerHTML = '<p style="color:#9ca3af;padding:24px;">No active loans. <a href="/dashboard/loans/request">Apply for a loan</a></p>';
        } else {
            loansGrid.innerHTML = loans.map(function(loan) {
                var paidPct = loan.original_amount > 0 ? ((1 - loan.current_balance / loan.original_amount) * 100).toFixed(0) : 0;
                return '<div class="-truistloan-card">' +
                    '<div class="-truistloan-card-header"><h3>' + loan.type + '</h3><span class="-truiststatus-badge -truiststatus-completed">Active</span></div>' +
                    '<div class="-truistloan-detail-row"><span class="-truistloan-detail-label">Original Amount</span><span class="-truistloan-detail-value">$' + loan.original_amount.toLocaleString(undefined, {minimumFractionDigits:2}) + '</span></div>' +
                    '<div class="-truistloan-detail-row"><span class="-truistloan-detail-label">Current Balance</span><span class="-truistloan-detail-value">$' + loan.current_balance.toLocaleString(undefined, {minimumFractionDigits:2}) + '</span></div>' +
                    '<div class="-truistloan-detail-row"><span class="-truistloan-detail-label">Monthly Payment</span><span class="-truistloan-detail-value">$' + loan.monthly_payment.toLocaleString(undefined, {minimumFractionDigits:2}) + '</span></div>' +
                    '<div class="-truistloan-detail-row"><span class="-truistloan-detail-label">APR</span><span class="-truistloan-detail-value">' + loan.apr + '%</span></div>' +
                    '<div class="-truistloan-detail-row"><span class="-truistloan-detail-label">Term</span><span class="-truistloan-detail-value">' + loan.term_months + ' months</span></div>' +
                    '<div class="-truistloan-progress">' +
                        '<div class="-truistloan-progress-bar"><div class="-truistloan-progress-fill" style="width:' + paidPct + '%"></div></div>' +
                        '<div class="-truistloan-progress-text"><span>' + paidPct + '% paid off</span><span>$' + loan.current_balance.toLocaleString(undefined, {minimumFractionDigits:2}) + ' remaining</span></div>' +
                    '</div>' +
                '</div>';
            }).join('');
        }
    }

    // Load pending applications
    var appsResult = await apiCall('/api/enroll/applications', 'GET');
    var appsDiv = document.getElementById('pending-applications');

    if (appsResult.ok) {
        var apps = appsResult.data.applications || [];
        if (apps.length === 0) {
            appsDiv.innerHTML = '<p style="color:#9ca3af;padding:24px;">No pending applications.</p>';
        } else {
            appsDiv.innerHTML = '<table class="-truisthistory-table"><thead><tr><th>Application ID</th><th>Type</th><th>Submitted</th><th>Status</th></tr></thead><tbody>' +
                apps.map(function(app) {
                    return '<tr><td>' + app.id + '</td><td>' + app.service_type + '</td><td>' + new Date(app.submitted_date).toLocaleDateString() + '</td><td><span class="-truiststatus-badge -truiststatus-' + (app.status === 'approved' ? 'completed' : app.status === 'pending_review' ? 'pending' : 'processing') + '">' + app.status + '</span></td></tr>';
                }).join('') +
            '</tbody></table>';
        }
    }
});
</script>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/loans/track.html
git commit -m "feat: add loan tracking template"
```

---

## Task 12: Create Credit Cards Template

**Files:**
- Create: `backend/templates/dashboard/credit-cards.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistview-header">
    <h1>Credit Cards</h1>
    <p class="-truistview-description">Manage your credit cards and explore new card products.</p>
</div>

<h2 style="font-size:18px;font-weight:600;margin-bottom:16px;">Your Credit Cards</h2>
<div class="-truistcredit-cards-grid" id="enrolled-cards-grid">
    <p style="color:#9ca3af;">Loading...</p>
</div>

<h2 style="font-size:18px;font-weight:600;margin-bottom:16px;margin-top:32px;">Explore Credit Cards</h2>
<div class="-truistproduct-catalog-grid">
    <div class="-truistproduct-catalog-card">
        <h3>Enjoy Cash</h3>
        <div class="-truistproduct-feature">2% cash back on dining and gas</div>
        <div class="-truistproduct-feature">0% annual fee</div>
        <div class="-truistproduct-feature">APR: 14.99% - 24.99%</div>
        <div class="-truistproduct-feature">Credit needed: Good - Excellent</div>
        <button class="-truistbtn-primary" style="margin-top:16px;width:100%;" onclick="openModal('cc-apply-modal')">Apply Now</button>
    </div>
    <div class="-truistproduct-catalog-card">
        <h3>Enjoy Travel</h3>
        <div class="-truistproduct-feature">3x points on travel purchases</div>
        <div class="-truistproduct-feature">$95 annual fee</div>
        <div class="-truistproduct-feature">APR: 15.99% - 24.99%</div>
        <div class="-truistproduct-feature">Credit needed: Good - Excellent</div>
        <button class="-truistbtn-primary" style="margin-top:16px;width:100%;" onclick="openModal('cc-apply-modal')">Apply Now</button>
    </div>
    <div class="-truistproduct-catalog-card">
        <h3>Enjoy Beyond</h3>
        <div class="-truistproduct-feature">1% cash back on all purchases</div>
        <div class="-truistproduct-feature">0% annual fee</div>
        <div class="-truistproduct-feature">APR: 9.99% - 18.99%</div>
        <div class="-truistproduct-feature">Credit needed: Good - Excellent</div>
        <button class="-truistbtn-primary" style="margin-top:16px;width:100%;" onclick="openModal('cc-apply-modal')">Apply Now</button>
    </div>
    <div class="-truistproduct-catalog-card">
        <h3>Secured Card</h3>
        <div class="-truistproduct-feature">1% cash back on all purchases</div>
        <div class="-truistproduct-feature">0% annual fee</div>
        <div class="-truistproduct-feature">APR: 24.99%</div>
        <div class="-truistproduct-feature">Credit needed: No credit needed</div>
        <button class="-truistbtn-primary" style="margin-top:16px;width:100%;" onclick="openModal('cc-apply-modal')">Apply Now</button>
    </div>
</div>

<!-- Credit Card Apply Modal -->
<div id="cc-apply-modal" class="-truistconnect-modal" style="display:none;">
    <div class="-truistconnect-modal-content">
        <span class="-truistclose" onclick="closeModalById('cc-apply-modal')">&times;</span>
        <h2>Apply for Credit Card</h2>
        <div class="-truistform-group">
            <label for="cc-type">Card Type</label>
            <select id="cc-type">
                <option value="Enjoy Cash">Enjoy Cash</option>
                <option value="Enjoy Travel">Enjoy Travel</option>
                <option value="Enjoy Beyond">Enjoy Beyond</option>
                <option value="Secured">Secured Card</option>
            </select>
        </div>
        <div class="-truistform-group">
            <label for="cc-limit">Requested Credit Limit ($)</label>
            <input type="number" id="cc-limit" placeholder="5000" min="500" step="100">
        </div>
        <div class="-truistform-actions">
            <button class="-truistbtn-primary" onclick="submitCCApplication()">Submit Application</button>
            <button class="-truistbtn-secondary" onclick="closeModalById('cc-apply-modal')">Cancel</button>
        </div>
    </div>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
    var result = await apiCall('/api/services/my-services', 'GET');
    var grid = document.getElementById('enrolled-cards-grid');

    if (result.ok) {
        var cards = result.data.credit_cards || [];
        if (cards.length === 0) {
            grid.innerHTML = '<p style="color:#9ca3af;padding:24px;">No credit cards enrolled yet. Apply for one below!</p>';
        } else {
            grid.innerHTML = cards.map(function(card) {
                var utilPct = card.credit_limit > 0 ? (card.balance / card.credit_limit * 100) : 0;
                var utilClass = utilPct < 30 ? '-truistutilization-low' : utilPct < 70 ? '-truistutilization-medium' : '-truistutilization-high';
                return '<div class="-truistcredit-card-item">' +
                    '<div class="-truistcredit-card-type">' + card.type + '</div>' +
                    '<div class="-truistcredit-card-number">' + card.card_number + '</div>' +
                    '<div class="-truistcredit-card-details">' +
                        '<div><div class="-truistcredit-card-detail-label">Balance</div><div class="-truistcredit-card-detail-value">$' + card.balance.toLocaleString(undefined, {minimumFractionDigits:2}) + '</div></div>' +
                        '<div><div class="-truistcredit-card-detail-label">Credit Limit</div><div class="-truistcredit-card-detail-value">$' + card.credit_limit.toLocaleString(undefined, {minimumFractionDigits:2}) + '</div></div>' +
                        '<div><div class="-truistcredit-card-detail-label">Available Credit</div><div class="-truistcredit-card-detail-value">$' + (card.credit_limit - card.balance).toLocaleString(undefined, {minimumFractionDigits:2}) + '</div></div>' +
                        '<div><div class="-truistcredit-card-detail-label">APR</div><div class="-truistcredit-card-detail-value">' + card.apr + '%</div></div>' +
                    '</div>' +
                    '<div class="-truistutilization-bar"><div class="-truistutilization-fill ' + utilClass + '" style="width:' + Math.min(utilPct, 100) + '%"></div></div>' +
                '</div>';
            }).join('');
        }
    }
});

async function submitCCApplication() {
    var type = document.getElementById('cc-type').value;
    var limit = parseFloat(document.getElementById('cc-limit').value);

    if (!limit || limit <= 0) {
        alert('Please enter a valid credit limit');
        return;
    }

    var result = await apiCall('/api/enroll/credit-card', 'POST', {
        type: type,
        credit_limit_requested: limit
    });

    if (result.ok) {
        alert('Application submitted! Application ID: ' + result.data.application_id);
        closeModalById('cc-apply-modal');
    } else {
        alert('Application failed: ' + (result.data.detail || 'Unknown error'));
    }
}
</script>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/credit-cards.html
git commit -m "feat: add credit cards template with enrolled cards and product catalog"
```

---

## Task 13: Create Bills Payment Template

**Files:**
- Create: `backend/templates/dashboard/payments/bills.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistview-header">
    <h1>Pay Bills</h1>
    <p class="-truistview-description">Pay your utilities, telecom, insurance, housing, and other recurring bills.</p>
</div>

<div style="display:grid;grid-template-columns:1fr 320px;gap:32px;">
    <div>
        {% for category in services.bills %}
        <div class="-truistbill-category-section">
            <h2>{{ category.name }}</h2>
            {% for item in category.submenu %}
            <div class="-truistbill-item-row">
                <span class="-truistbill-item-name">{{ item.name }}</span>
                <button class="-truistbill-pay-btn" onclick="openBillPayModal('{{ category.name }}', '{{ item.name }}')">Pay</button>
            </div>
            {% endfor %}
        </div>
        {% endfor %}
    </div>

    <div>
        <div class="-truistform-card" style="position:sticky;top:100px;">
            <h2>Recent Payments</h2>
            <div id="recent-bill-payments" style="font-size:13px;color:#6b7280;">
                Loading...
            </div>
        </div>
    </div>
</div>

<!-- Bill Pay Modal -->
<div id="bill-pay-modal" class="-truistconnect-modal" style="display:none;">
    <div class="-truistconnect-modal-content">
        <span class="-truistclose" onclick="closeModalById('bill-pay-modal')">&times;</span>
        <h2 id="bill-pay-modal-title">Pay Bill</h2>
        <input type="hidden" id="bill-pay-category">
        <input type="hidden" id="bill-pay-name">

        <div class="-truistform-group">
            <label for="bill-from-account">Pay From Account</label>
            <select id="bill-from-account">
                <option value="">Select account...</option>
                {% for account in accounts %}
                <option value="{{ account.id }}">{{ account.type }} ({{ account.accountNumber }}) - ${{ "{:,.2f}".format(account.balance) }}</option>
                {% endfor %}
            </select>
        </div>

        <div class="-truistform-group">
            <label for="bill-amount">Amount ($)</label>
            <input type="number" id="bill-amount" placeholder="0.00" min="0.01" step="0.01">
        </div>

        <div class="-truistform-actions">
            <button class="-truistbtn-primary" onclick="submitBillPayment(document.getElementById('bill-pay-category').value, document.getElementById('bill-pay-name').value)">Confirm Payment</button>
            <button class="-truistbtn-secondary" onclick="closeModalById('bill-pay-modal')">Cancel</button>
        </div>
    </div>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
    var result = await apiCall('/api/payments/bill/history', 'GET');
    var div = document.getElementById('recent-bill-payments');

    if (result.ok && result.data.payments.length > 0) {
        div.innerHTML = result.data.payments.slice(0, 10).map(function(p) {
            return '<div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #f3f4f6;">' +
                '<div><div style="font-weight:500;color:#111827;">' + p.biller_name + '</div><div style="font-size:12px;">' + new Date(p.created_at).toLocaleDateString() + '</div></div>' +
                '<div style="font-weight:500;">$' + p.amount.toFixed(2) + '</div>' +
            '</div>';
        }).join('');
    } else {
        div.innerHTML = '<p style="padding:16px 0;">No recent payments.</p>';
    }
});
</script>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/payments/bills.html
git commit -m "feat: add bill payment template"
```

---

## Task 14: Create Zelle Template

**Files:**
- Create: `backend/templates/dashboard/payments/zelle.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistinfo-hero">
    <h1>Send Money Instantly with Zelle</h1>
    <p>Send and receive money directly between bank accounts in the US — no fees, no waiting.</p>
    <button class="-truistconnect-btn" onclick="openModal('zelle-connect-modal')">Connect Zelle Account</button>
</div>

<div class="-truistinfo-steps">
    <div class="-truistinfo-step">
        <div class="-truistinfo-step-number">1</div>
        <h4>Enter Recipient</h4>
        <p>Add the email or phone number of the person you want to send money to.</p>
    </div>
    <div class="-truistinfo-step">
        <div class="-truistinfo-step-number">2</div>
        <h4>Enter Amount</h4>
        <p>Choose how much to send. Zelle supports transfers up to $5,000 per day.</p>
    </div>
    <div class="-truistinfo-step">
        <div class="-truistinfo-step-number">3</div>
        <h4>Send</h4>
        <p>Confirm and send. Money typically arrives within minutes.</p>
    </div>
</div>

<div class="-truistinfo-features">
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 1v22M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>No Fees</h3>
        <p>Radisson Bank charges zero fees for sending or receiving money with Zelle.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 6v6l4 2" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Instant Delivery</h3>
        <p>Money is sent directly between banks and typically arrives within minutes.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Safe & Secure</h3>
        <p>Zelle is backed by major US banks with industry-leading security.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="7" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M23 21v-2a4 4 0 0 0-3-3.87" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16 3.13a4 4 0 0 1 0 7.75" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Works for Anyone</h3>
        <p>Send to anyone with a US bank account — they don't need to be a Radisson customer.</p>
    </div>
</div>

<div class="-truistfaq-section">
    <h2>Frequently Asked Questions</h2>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">What are the transfer limits?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Daily limit: $5,000. Weekly limit: $10,000. Monthly limit: $20,000. Limits may vary based on account history and standing.</div>
    </div>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">How long does delivery take?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Most transfers arrive within minutes. In rare cases, it may take up to 1-3 business days depending on the recipient's bank.</div>
    </div>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">Can I cancel a transfer?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">You can cancel a pending transfer. Once the recipient has enrolled with Zelle, the transfer cannot be cancelled. Always verify recipient details before sending.</div>
    </div>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">Is Zelle safe and secure?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Yes. Zelle uses industry-leading encryption and fraud monitoring. Your account information is never shared with the recipient.</div>
    </div>
</div>

<!-- Zelle Connect Modal -->
<div id="zelle-connect-modal" class="-truistconnect-modal" style="display:none;">
    <div class="-truistconnect-modal-content">
        <span class="-truistclose" onclick="closeModalById('zelle-connect-modal')">&times;</span>
        <h2>Connect Your Zelle Account</h2>
        <div class="-truistform-group">
            <label for="zelle-contact">Phone Number or Email</label>
            <input type="text" id="zelle-contact" placeholder="phone or email">
        </div>
        <div class="-truistcheckbox-group">
            <input type="checkbox" id="zelle-agree">
            <label for="zelle-agree">I agree to the Zelle terms and conditions and authorize Radisson Bank to link my account.</label>
        </div>
        <div class="-truistform-actions">
            <button class="-truistbtn-primary" onclick="connectZelle()">Connect Account</button>
            <button class="-truistbtn-secondary" onclick="closeModalById('zelle-connect-modal')">Cancel</button>
        </div>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/payments/zelle.html
git commit -m "feat: add Zelle informational page template"
```

---

## Task 15: Create CashApp Template

**Files:**
- Create: `backend/templates/dashboard/payments/cashapp.html`

- [ ] **Step 1: Create the template file**

```html
{% extends "dashboard_base.html" %}

{% block content %}
<div class="-truistinfo-hero">
    <h1>Link Your CashApp to Radisson Bank</h1>
    <p>Send, receive, invest, and get paid early — all connected to your Radisson account.</p>
    <button class="-truistconnect-btn" onclick="openModal('cashapp-connect-modal')">Connect CashApp</button>
</div>

<div class="-truistinfo-features">
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M17 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 11V9a4 4 0 0 1 4-4h14" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 23l-4-4 4-4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M21 13v2a4 4 0 0 1-4 4H3" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Send & Receive</h3>
        <p>Send money to friends and family instantly using your $cashtag.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Invest in Stocks</h3>
        <p>Buy and sell stocks with as little as $1. Grow your portfolio from your phone.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 6v6l4 2" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Get Paid Early</h3>
        <p>Receive your direct deposit up to 2 days early with Cash App.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 2L2 7l10 5 10-5-10-5z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2 17l10 5 10-5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2 12l10 5 10-5" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Bitcoin</h3>
        <p>Buy, sell, and hold Bitcoin directly in your Cash App balance.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><rect x="2" y="5" width="20" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2 10h20" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Cash Card</h3>
        <p>Get a free Visa debit card with instant discounts at select merchants.</p>
    </div>
    <div class="-truistinfo-feature-card">
        <div class="-truistinfo-feature-icon">
            <svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        </div>
        <h3>Secure Linking</h3>
        <p>Your Radisson account details are encrypted and never shared with Cash App.</p>
    </div>
</div>

<div class="-truistfaq-section">
    <h2>Frequently Asked Questions</h2>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">How does linking work?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Enter your Cash App $cashtag and the email or phone associated with your Cash App account. Radisson will verify the link and enable transfers between your accounts.</div>
    </div>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">Are there fees?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Radisson Bank does not charge fees for linking Cash App. Standard Cash App fees may apply for instant transfers or Bitcoin transactions.</div>
    </div>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">What can I do with CashApp?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Send and receive money, invest in stocks, buy Bitcoin, get a Cash Card with instant discounts, and receive direct deposits up to 2 days early.</div>
    </div>
    <div class="-truistfaq-item">
        <button class="-truistfaq-question" onclick="toggleFaq(this)">How do I unlink my account?<svg viewBox="0 0 24 24" width="16" height="16"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
        <div class="-truistfaq-answer">Go to Settings > Connected Services in the Radisson dashboard and click "Disconnect" next to Cash App. You can also unlink from within Cash App settings.</div>
    </div>
</div>

<!-- CashApp Connect Modal -->
<div id="cashapp-connect-modal" class="-truistconnect-modal" style="display:none;">
    <div class="-truistconnect-modal-content">
        <span class="-truistclose" onclick="closeModalById('cashapp-connect-modal')">&times;</span>
        <h2>Connect Your CashApp</h2>
        <div class="-truistform-group">
            <label for="cashapp-cashtag">Cash App $cashtag</label>
            <input type="text" id="cashapp-cashtag" placeholder="$yourcashtag">
        </div>
        <div class="-truistform-group">
            <label for="cashapp-contact">Email or Phone (associated with Cash App)</label>
            <input type="text" id="cashapp-contact" placeholder="email or phone">
        </div>
        <div class="-truistcheckbox-group">
            <input type="checkbox" id="cashapp-agree">
            <label for="cashapp-agree">I agree to the Cash App terms and authorize Radisson Bank to link my account.</label>
        </div>
        <div class="-truistform-actions">
            <button class="-truistbtn-primary" onclick="connectCashApp()">Connect Account</button>
            <button class="-truistbtn-secondary" onclick="closeModalById('cashapp-connect-modal')">Cancel</button>
        </div>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/payments/cashapp.html
git commit -m "feat: add CashApp informational page template"
```

---

## Task 16: Create Template Directories

**Files:**
- Create: `backend/templates/dashboard/transfers/` directory
- Create: `backend/templates/dashboard/loans/` directory
- Create: `backend/templates/dashboard/payments/` directory

- [ ] **Step 1: Create directories (may already exist from previous steps)**

```bash
mkdir -p backend/templates/dashboard/transfers
mkdir -p backend/templates/dashboard/loans
mkdir -p backend/templates/dashboard/payments
```

- [ ] **Step 2: Commit**

```bash
git add backend/templates/dashboard/
git commit -m "feat: create template directories for dashboard sections"
```

---

## Task 17: Final Integration Test

**Files:** None (verification only)

- [ ] **Step 1: Verify server starts without errors**

```bash
cd /home/taliban/websites/radisson-bank/backend && python -c "from main import app; print('App OK')"
```
Expected: `App OK`

- [ ] **Step 2: Test all new endpoints return 200 or 401**

```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/transfers/domestic
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/transfers/foreign
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/loans/request
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/loans/track
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/credit-cards
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/payments/bills
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/payments/zelle
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/dashboard/payments/cashapp
```
Expected: All return `200`

- [ ] **Step 3: Test API endpoints return 401 (not authenticated)**

```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/api/transfers/domestic/history
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/api/transfers/foreign/history
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/api/payments/bill/history
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/api/payments/zelle/status
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/api/payments/cashapp/status
```
Expected: All return `401` (authentication required)

- [ ] **Step 4: Verify sidebar renders with collapsible groups**

```bash
curl -s http://localhost:8069/dashboard/home | grep -c "truistnav-group"
```
Expected: `> 0` (groups are present in sidebar)

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "feat: complete user dashboard with transfers, loans, credit cards, and payments"
```
