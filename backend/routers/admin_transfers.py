from fastapi import APIRouter, HTTPException, Request, Depends
from datetime import datetime, timezone
from bson import ObjectId
from typing import Optional
import secrets

from database import db
from schemas import (
    WireTransferCreate, WireTransferUpdate, WireTransferResponse,
    NotificationCreate, NotificationUpdate, NotificationResponse,
    ModifyBalanceRequest
)

router = APIRouter(prefix="/api/admin", tags=["admin-transfers"])


def sanitize_doc(doc):
    """Convert MongoDB _id to string for JSON serialization."""
    if "_id" in doc:
        doc["id"] = str(doc["_id"])
        del doc["_id"]
    return doc


async def get_current_admin_user(request: Request) -> dict:
    """Verify user is admin role"""
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session = await db.db.sessions.find_one({
        "session_id": session_id,
        "expires_at": {"$gt": datetime.now(timezone.utc)}
    })
    
    if not session:
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = await db.db.users.find_one({"_id": ObjectId(session["user_id"])})
    
    if not user or user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return user


def require_admin(admin: dict = Depends(get_current_admin_user)):
    return admin


def generate_transfer_id() -> str:
    return "TXF-" + secrets.token_hex(8).upper()


# ==================== Credit Account ====================

@router.post("/transfers/credit")
async def credit_account(transfer: WireTransferCreate, admin: dict = Depends(require_admin)):
    """Admin credits (wire transfers) money to a user account."""
    # Find target account
    target_account = await db.db.enrolled_accounts.find_one({"account_number": transfer.to_account_id})
    if not target_account:
        raise HTTPException(status_code=404, detail="Target account not found")
    
    # Update balance
    new_balance = target_account.get("balance", 0) + transfer.amount
    await db.db.enrolled_accounts.update_one(
        {"_id": target_account["_id"]},
        {"$set": {"balance": new_balance}}
    )
    
    # Create wire transfer record
    now = datetime.now(timezone.utc)
    transfer_doc = {
        "transfer_id": generate_transfer_id(),
        "type": "credit",
        "source": "admin",
        "from_account_id": transfer.from_account_id or "ADMIN-TREASURY",
        "to_account_id": transfer.to_account_id,
        "amount": transfer.amount,
        "description": transfer.description or "Admin credit",
        "reference_number": transfer.reference_number or None,
        "category": transfer.category or "transfer",
        "merchant_name": transfer.merchant_name or "Admin Transfer",
        "admin_id": str(admin["_id"]),
        "admin_name": f"{admin.get('first_name', '')} {admin.get('last_name', '')}".strip(),
        "user_id": target_account.get("user_id", ""),
        "status": "completed",
        "created_at": now,
        "updated_at": now
    }
    
    result = await db.db.wire_transfers.insert_one(transfer_doc)
    transfer_doc["_id"] = result.inserted_id
    
    # Create transaction record for the target user's account
    tx_doc = {
        "id": str(ObjectId()),
        "user_id": target_account.get("user_id", ""),
        "account_id": transfer.to_account_id,
        "date": now,
        "description": transfer.description or f"Admin Credit via {transfer.from_account_id or 'ADMIN-TREASURY'}",
        "amount": transfer.amount,
        "category": transfer.category or "transfer",
        "merchant_name": transfer.merchant_name or "Admin Transfer",
        "reference_number": transfer.reference_number or transfer_doc["transfer_id"],
        "type": "credit",
        "status": "completed",
        "created_at": now
    }
    await db.db.transactions.insert_one(tx_doc)
    
    return {
        "message": "Account credited successfully",
        "transfer_id": transfer_doc["transfer_id"],
        "account_id": transfer.to_account_id,
        "amount": transfer.amount,
        "new_balance": new_balance
    }


# ==================== Debit Account ====================

@router.post("/transfers/debit")
async def debit_account(transfer: WireTransferCreate, admin: dict = Depends(require_admin)):
    """Admin debits (wire transfers) money from a user account."""
    # Find target account
    target_account = await db.db.enrolled_accounts.find_one({"account_number": transfer.to_account_id})
    if not target_account:
        raise HTTPException(status_code=404, detail="Target account not found")
    
    current_balance = target_account.get("balance", 0)
    if current_balance < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Update balance
    new_balance = current_balance - transfer.amount
    await db.db.enrolled_accounts.update_one(
        {"_id": target_account["_id"]},
        {"$set": {"balance": new_balance}}
    )
    
    # Create wire transfer record
    now = datetime.now(timezone.utc)
    transfer_doc = {
        "transfer_id": generate_transfer_id(),
        "type": "debit",
        "source": "admin",
        "from_account_id": transfer.to_account_id,
        "to_account_id": transfer.from_account_id or "ADMIN-TREASURY",
        "amount": transfer.amount,
        "description": transfer.description or "Admin debit",
        "reference_number": transfer.reference_number or None,
        "category": transfer.category or "transfer",
        "merchant_name": transfer.merchant_name or "Admin Transfer",
        "admin_id": str(admin["_id"]),
        "admin_name": f"{admin.get('first_name', '')} {admin.get('last_name', '')}".strip(),
        "user_id": target_account.get("user_id", ""),
        "status": "completed",
        "created_at": now,
        "updated_at": now
    }
    
    result = await db.db.wire_transfers.insert_one(transfer_doc)
    transfer_doc["_id"] = result.inserted_id
    
    # Create transaction record for the target user's account
    tx_doc = {
        "id": str(ObjectId()),
        "user_id": target_account.get("user_id", ""),
        "account_id": transfer.to_account_id,
        "date": now,
        "description": transfer.description or f"Admin Debit to {transfer.from_account_id or 'ADMIN-TREASURY'}",
        "amount": -transfer.amount,
        "category": transfer.category or "transfer",
        "merchant_name": transfer.merchant_name or "Admin Transfer",
        "reference_number": transfer.reference_number or transfer_doc["transfer_id"],
        "type": "debit",
        "status": "completed",
        "created_at": now
    }
    await db.db.transactions.insert_one(tx_doc)
    
    return {
        "message": "Account debited successfully",
        "transfer_id": transfer_doc["transfer_id"],
        "account_id": transfer.to_account_id,
        "amount": transfer.amount,
        "new_balance": new_balance
    }


# ==================== Client Transfers (user-initiated) ====================

@router.get("/transfers/client")
async def list_client_transfers(
    user_id: Optional[str] = None,
    page: int = 1,
    limit: int = 50,
    admin: dict = Depends(require_admin)
):
    """List wire transfers initiated by clients/users."""
    query = {"source": "client"}
    if user_id:
        query["user_id"] = user_id
    
    skip = (page - 1) * limit
    total = await db.db.wire_transfers.count_documents(query)
    transfers = await db.db.wire_transfers.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    # Enrich with user info
    for t in transfers:
        sanitize_doc(t)
        if isinstance(t.get("created_at"), datetime):
            t["created_at"] = t["created_at"].isoformat()
        if isinstance(t.get("updated_at"), datetime):
            t["updated_at"] = t["updated_at"].isoformat()
        
        user = await db.db.users.find_one({"_id": ObjectId(t["user_id"])}) if t.get("user_id") else None
        t["user_name"] = f"{user['first_name']} {user['last_name']}" if user else "Unknown"
        t["user_email"] = user["email"] if user else "Unknown"
    
    return {
        "transfers": transfers,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }


@router.put("/transfers/client/{transfer_id}")
async def update_client_transfer(transfer_id: str, update: WireTransferUpdate, admin: dict = Depends(require_admin)):
    """Update a client-initiated wire transfer."""
    transfer = await db.db.wire_transfers.find_one({"transfer_id": transfer_id})
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.get("source") != "client":
        raise HTTPException(status_code=400, detail="Not a client transfer")
    
    update_data = update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    await db.db.wire_transfers.update_one(
        {"transfer_id": transfer_id},
        {"$set": update_data}
    )
    
    return {"message": "Transfer updated", "transfer_id": transfer_id}


@router.delete("/transfers/client/{transfer_id}")
async def delete_client_transfer(transfer_id: str, admin: dict = Depends(require_admin)):
    """Delete a client-initiated wire transfer."""
    transfer = await db.db.wire_transfers.find_one({"transfer_id": transfer_id})
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.get("source") != "client":
        raise HTTPException(status_code=400, detail="Not a client transfer")
    
    await db.db.wire_transfers.delete_one({"transfer_id": transfer_id})
    return {"message": "Transfer deleted", "transfer_id": transfer_id}


# ==================== Admin Transfers (admin-initiated) ====================

@router.get("/transfers/admin")
async def list_admin_transfers(
    user_id: Optional[str] = None,
    page: int = 1,
    limit: int = 50,
    admin: dict = Depends(require_admin)
):
    """List wire transfers initiated by admin."""
    query = {"source": "admin"}
    if user_id:
        query["user_id"] = user_id
    
    skip = (page - 1) * limit
    total = await db.db.wire_transfers.count_documents(query)
    transfers = await db.db.wire_transfers.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    for t in transfers:
        sanitize_doc(t)
        if isinstance(t.get("created_at"), datetime):
            t["created_at"] = t["created_at"].isoformat()
        if isinstance(t.get("updated_at"), datetime):
            t["updated_at"] = t["updated_at"].isoformat()
        
        user = await db.db.users.find_one({"_id": ObjectId(t["user_id"])}) if t.get("user_id") else None
        t["user_name"] = f"{user['first_name']} {user['last_name']}" if user else "Unknown"
        t["user_email"] = user["email"] if user else "Unknown"
    
    return {
        "transfers": transfers,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }


@router.put("/transfers/admin/{transfer_id}")
async def update_admin_transfer(transfer_id: str, update: WireTransferUpdate, admin: dict = Depends(require_admin)):
    """Update an admin-initiated wire transfer."""
    transfer = await db.db.wire_transfers.find_one({"transfer_id": transfer_id})
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.get("source") != "admin":
        raise HTTPException(status_code=400, detail="Not an admin transfer")
    
    update_data = update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    await db.db.wire_transfers.update_one(
        {"transfer_id": transfer_id},
        {"$set": update_data}
    )
    
    return {"message": "Transfer updated", "transfer_id": transfer_id}


@router.delete("/transfers/admin/{transfer_id}")
async def delete_admin_transfer(transfer_id: str, admin: dict = Depends(require_admin)):
    """Delete an admin-initiated wire transfer."""
    transfer = await db.db.wire_transfers.find_one({"transfer_id": transfer_id})
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.get("source") != "admin":
        raise HTTPException(status_code=400, detail="Not an admin transfer")
    
    await db.db.wire_transfers.delete_one({"transfer_id": transfer_id})
    return {"message": "Transfer deleted", "transfer_id": transfer_id}


# ==================== Modify Balance ====================

@router.put("/accounts/{account_id}/balance")
async def modify_balance(account_id: str, request_body: ModifyBalanceRequest, admin: dict = Depends(require_admin)):
    """Directly modify account balance."""
    account = await db.db.enrolled_accounts.find_one({"account_number": account_id})
    if not account:
        # Try by ObjectId
        try:
            account = await db.db.enrolled_accounts.find_one({"_id": ObjectId(account_id)})
        except Exception:
            pass
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    old_balance = account.get("balance", 0)
    new_balance = request_body.new_balance
    
    await db.db.enrolled_accounts.update_one(
        {"_id": account["_id"]},
        {"$set": {"balance": new_balance}}
    )
    
    # Log the balance modification as a transfer
    now = datetime.now(timezone.utc)
    diff = new_balance - old_balance
    transfer_doc = {
        "transfer_id": generate_transfer_id(),
        "type": "credit" if diff > 0 else "debit",
        "source": "admin",
        "from_account_id": "BALANCE-ADJUSTMENT",
        "to_account_id": account.get("account_number", account_id),
        "amount": abs(diff),
        "description": request_body.reason or f"Balance modified from ${old_balance:.2f} to ${new_balance:.2f}",
        "reference_number": None,
        "category": "transfer",
        "merchant_name": "Balance Adjustment",
        "admin_id": str(admin["_id"]),
        "admin_name": f"{admin.get('first_name', '')} {admin.get('last_name', '')}".strip(),
        "user_id": account.get("user_id", ""),
        "status": "completed",
        "created_at": now,
        "updated_at": now
    }
    await db.db.wire_transfers.insert_one(transfer_doc)
    
    # Create transaction record
    tx_doc = {
        "id": str(ObjectId()),
        "user_id": account.get("user_id", ""),
        "account_id": account.get("account_number", account_id),
        "date": now,
        "description": request_body.reason or f"Balance adjustment: ${old_balance:.2f} → ${new_balance:.2f}",
        "amount": diff,
        "category": "transfer",
        "merchant_name": "Balance Adjustment",
        "reference_number": transfer_doc["transfer_id"],
        "type": "credit" if diff > 0 else "debit",
        "status": "completed",
        "created_at": now
    }
    await db.db.transactions.insert_one(tx_doc)
    
    return {
        "message": "Balance modified successfully",
        "account_id": account_id,
        "old_balance": old_balance,
        "new_balance": new_balance,
        "difference": new_balance - old_balance
    }


# ==================== Notifications ====================

@router.post("/notifications")
async def send_notification(notification: NotificationCreate, admin: dict = Depends(require_admin)):
    """Send notification to user(s) or broadcast."""
    now = datetime.now(timezone.utc)
    
    if notification.is_broadcast:
        # Send to all active users
        active_users = await db.db.users.find({"is_active": True}).to_list(length=10000)
        notifications = []
        for user in active_users:
            doc = {
                "title": notification.title,
                "message": notification.message,
                "type": notification.type,
                "recipient_id": str(user["_id"]),
                "is_broadcast": True,
                "admin_id": str(admin["_id"]),
                "read": False,
                "created_at": now
            }
            notifications.append(doc)
        
        if notifications:
            await db.db.notifications.insert_many(notifications)
        
        return {
            "message": f"Broadcast notification sent to {len(notifications)} users",
            "recipients": len(notifications)
        }
    else:
        # Send to specific user
        if not notification.recipient_id:
            raise HTTPException(status_code=400, detail="recipient_id required for non-broadcast")
        
        doc = {
            "title": notification.title,
            "message": notification.message,
            "type": notification.type,
            "recipient_id": notification.recipient_id,
            "is_broadcast": False,
            "admin_id": str(admin["_id"]),
            "read": False,
            "created_at": now
        }
        
        result = await db.db.notifications.insert_one(doc)
        
        return {
            "message": "Notification sent",
            "notification_id": str(result.inserted_id)
        }


@router.get("/notifications")
async def list_notifications(
    recipient_id: Optional[str] = None,
    page: int = 1,
    limit: int = 50,
    admin: dict = Depends(require_admin)
):
    """List all notifications sent by admin."""
    query = {}
    if recipient_id:
        query["recipient_id"] = recipient_id
    
    skip = (page - 1) * limit
    total = await db.db.notifications.count_documents(query)
    notifications = await db.db.notifications.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    for n in notifications:
        sanitize_doc(n)
        if isinstance(n.get("created_at"), datetime):
            n["created_at"] = n["created_at"].isoformat()
        # Get recipient info
        if n.get("recipient_id"):
            user = await db.db.users.find_one({"_id": ObjectId(n["recipient_id"])})
            n["recipient_name"] = f"{user['first_name']} {user['last_name']}" if user else "Unknown"
            n["recipient_email"] = user["email"] if user else "Unknown"
        else:
            n["recipient_name"] = "All Users"
            n["recipient_email"] = ""
    
    return {
        "notifications": notifications,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }


@router.delete("/notifications/{notification_id}")
async def delete_notification(notification_id: str, admin: dict = Depends(require_admin)):
    """Delete a notification."""
    result = await db.db.notifications.delete_one({"_id": ObjectId(notification_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"message": "Notification deleted"}


@router.get("/notifications/stats")
async def notification_stats(admin: dict = Depends(require_admin)):
    """Get notification statistics."""
    total = await db.db.notifications.count_documents({})
    unread = await db.db.notifications.count_documents({"read": False})
    broadcast = await db.db.notifications.count_documents({"is_broadcast": True})
    
    return {
        "total": total,
        "unread": unread,
        "broadcast": broadcast
    }
