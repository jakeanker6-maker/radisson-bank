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

    service_array = f"enrolled_services.{source_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": transfer.from_account_id},
        {"$set": {f"{service_array}.$.balance": current_balance - transfer.amount}}
    )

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

    service_array = f"enrolled_services.{source_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": transfer.from_account_id},
        {"$set": {f"{service_array}.$.balance": current_balance - total_debit}}
    )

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
