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

    service_array = f"enrolled_services.{source_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": payment.from_account_id},
        {"$set": {f"{service_array}.$.balance": current_balance - payment.amount}}
    )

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
