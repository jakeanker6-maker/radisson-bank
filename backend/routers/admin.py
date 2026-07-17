from fastapi import APIRouter, HTTPException, Request, Depends
from datetime import datetime, timezone, timedelta
from bson import ObjectId
from typing import Optional
import random

from database import db
from schemas import (
    UserCreate, UserUpdate, AdminUserResponse,
    EnrolledAccount, EnrolledAccountCreate, Transaction, TransactionCreate
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ==================== Admin Authentication Middleware ====================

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
    """Dependency to require admin access"""
    return admin


# ==================== Admin Endpoints ====================

@router.get("/verify-admin")
async def verify_admin(admin: dict = Depends(require_admin)):
    """Test admin access"""
    return {
        "status": "ok",
        "admin": True,
        "email": admin["email"],
        "name": f"{admin['first_name']} {admin['last_name']}"
    }


@router.get("/users")
async def list_users(
    search: Optional[str] = None,
    role: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    admin: dict = Depends(require_admin)
):
    """List users with search, role filter, and pagination"""
    query = {}
    
    if search:
        query["$or"] = [
            {"email": {"$regex": search, "$options": "i"}},
            {"first_name": {"$regex": search, "$options": "i"}},
            {"last_name": {"$regex": search, "$options": "i"}}
        ]
    
    if role:
        query["role"] = role
    
    skip = (page - 1) * limit
    
    total = await db.db.users.count_documents(query)
    users = await db.db.users.find(query).skip(skip).limit(limit).to_list(length=limit)
    
    # Get enrolled services for each user
    user_list = []
    for user in users:
        services = await db.db.enrolled_accounts.find({"user_id": str(user["_id"])}).to_list(length=100)
        enrolled_services = {}
        for svc in services:
            # Convert ObjectId to string for JSON serialization
            svc["id"] = str(svc.get("_id", ""))
            if "_id" in svc:
                del svc["_id"]
            if "opened_date" in svc and hasattr(svc["opened_date"], "isoformat"):
                svc["opened_date"] = svc["opened_date"].isoformat()
            enrolled_services[svc["account_type"]] = svc
        
        user_list.append({
            "id": str(user["_id"]),
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "phone": user.get("phone"),
            "role": user.get("role", "user"),
            "created_at": user["created_at"].isoformat() if user.get("created_at") else None,
            "is_active": user.get("is_active", True),
            "enrolled_services": enrolled_services
        })
    
    return {
        "users": user_list,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }


@router.get("/users/{user_id}")
async def get_user(user_id: str, admin: dict = Depends(require_admin)):
    """Get single user with services"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    user = await db.db.users.find_one({"_id": user_oid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get enrolled accounts
    accounts = await db.db.enrolled_accounts.find({"user_id": user_id}).to_list(length=100)
    
    # Get pending applications
    applications = await db.db.pending_applications.find({"user_id": user_id}).to_list(length=50)
    
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "first_name": user["first_name"],
        "last_name": user["last_name"],
        "phone": user.get("phone"),
        "role": user.get("role", "user"),
        "created_at": user["created_at"].isoformat() if user.get("created_at") else None,
        "updated_at": user["updated_at"].isoformat() if user.get("updated_at") else None,
        "is_active": user.get("is_active", True),
        "preferences": user.get("preferences", {}),
        "addresses": user.get("addresses", []),
        "enrolled_accounts": accounts,
        "pending_applications": applications
    }


@router.post("/users")
async def create_user(user_data: UserCreate, admin: dict = Depends(require_admin)):
    """Create a new user"""
    existing = await db.db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    from auth import get_password_hash
    
    user_doc = {
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "first_name": user_data.first_name,
        "last_name": user_data.last_name,
        "phone": user_data.phone,
        "role": user_data.role,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "preferences": {"language": "en", "notifications": {"email": True, "sms": True}},
        "addresses": [],
        "is_active": True
    }
    
    result = await db.db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    return {
        "id": str(user_doc["_id"]),
        "email": user_doc["email"],
        "first_name": user_doc["first_name"],
        "last_name": user_doc["last_name"],
        "role": user_doc["role"],
        "created_at": user_doc["created_at"].isoformat()
    }


@router.put("/users/{user_id}")
async def update_user(user_id: str, user_update: UserUpdate, admin: dict = Depends(require_admin)):
    """Update user details"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    existing = await db.db.users.find_one({"_id": user_oid})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_update.model_dump(exclude_unset=True)
    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc)
    
    await db.db.users.update_one({"_id": user_oid}, {"$set": update_data})
    
    updated_user = await db.db.users.find_one({"_id": user_oid})
    
    return {
        "id": str(updated_user["_id"]),
        "email": updated_user["email"],
        "first_name": updated_user["first_name"],
        "last_name": updated_user["last_name"],
        "phone": updated_user.get("phone"),
        "role": updated_user.get("role", "user"),
        "is_active": updated_user.get("is_active", True),
        "updated_at": updated_user["updated_at"].isoformat()
    }


@router.delete("/users/{user_id}")
async def delete_user(user_id: str, admin: dict = Depends(require_admin)):
    """Soft delete user (set is_active=False)"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    existing = await db.db.users.find_one({"_id": user_oid})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    await db.db.users.update_one(
        {"_id": user_oid},
        {"$set": {"is_active": False, "updated_at": datetime.now(timezone.utc)}}
    )
    
    return {"message": "User deactivated successfully", "user_id": user_id}


@router.put("/users/{user_id}/restrict")
async def restrict_user(user_id: str, admin: dict = Depends(require_admin)):
    """Restrict user activity (toggle restrict flag)"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    existing = await db.db.users.find_one({"_id": user_oid})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_status = not existing.get("is_restricted", False)
    await db.db.users.update_one(
        {"_id": user_oid},
        {"$set": {"is_restricted": new_status, "updated_at": datetime.now(timezone.utc)}}
    )
    
    action = "restricted" if new_status else "unrestricted"
    return {"message": f"User {action} successfully", "user_id": user_id, "is_restricted": new_status}


@router.put("/users/{user_id}/deactivate-login")
async def deactivate_login(user_id: str, admin: dict = Depends(require_admin)):
    """Deactivate user login (set is_active=False)"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    existing = await db.db.users.find_one({"_id": user_oid})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    await db.db.users.update_one(
        {"_id": user_oid},
        {"$set": {"is_active": False, "updated_at": datetime.now(timezone.utc)}}
    )
    
    # Invalidate all sessions
    await db.db.sessions.delete_many({"user_id": user_id})
    
    return {"message": "Login deactivated successfully", "user_id": user_id}


@router.put("/users/{user_id}/activate-login")
async def activate_login(user_id: str, admin: dict = Depends(require_admin)):
    """Activate user login (set is_active=True)"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    existing = await db.db.users.find_one({"_id": user_oid})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    await db.db.users.update_one(
        {"_id": user_oid},
        {"$set": {"is_active": True, "updated_at": datetime.now(timezone.utc)}}
    )
    
    return {"message": "Login activated successfully", "user_id": user_id}


# ==================== Account Management ====================

@router.get("/accounts")
async def list_accounts(
    account_type: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    admin: dict = Depends(require_admin)
):
    """List all enrolled accounts"""
    query = {}
    
    if account_type:
        query["account_type"] = account_type
    
    if status:
        query["status"] = status
    
    skip = (page - 1) * limit
    
    total = await db.db.enrolled_accounts.count_documents(query)
    accounts = await db.db.enrolled_accounts.find(query).skip(skip).limit(limit).to_list(length=limit)
    
    # Serialize ObjectIds for JSON
    for acc in accounts:
        acc["id"] = str(acc.get("_id", ""))
        if "_id" in acc:
            del acc["_id"]
        if "opened_date" in acc and hasattr(acc["opened_date"], "isoformat"):
            acc["opened_date"] = acc["opened_date"].isoformat()
    
    return {
        "accounts": accounts,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }


@router.post("/accounts/{account_id}/transactions/seed")
async def seed_transactions(account_id: str, count: int = 10, admin: dict = Depends(require_admin)):
    """Seed random transactions for an account"""
    # Get account info
    account = await db.db.enrolled_accounts.find_one({"_id": ObjectId(account_id)})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    categories = ["income", "shopping", "groceries", "entertainment", "transfer", "bills", "dining", "travel", "other"]
    merchants = [
        "Walmart", "Target", "Amazon", "Costco", "Starbucks", "Shell Gas",
        "Netflix", "Spotify", "Uber", "Lyft", "Whole Foods", "CVS Pharmacy",
        "Bank Transfer", "Payroll Deposit", "Electric Company", "Water Bill"
    ]
    
    transactions = []
    now = datetime.now(timezone.utc)
    
    for i in range(count):
        is_income = random.choice([True, False]) and categories[0] == "income"
        category = random.choice(categories)
        
        if category == "income":
            amount = random.uniform(500, 5000)
        else:
            amount = -random.uniform(10, 500)
        
        days_ago = random.randint(0, 90)
        tx_date = now - timedelta(days=days_ago)
        
        tx_doc = {
            "user_id": account["user_id"],
            "account_id": account["account_number"],
            "date": tx_date,
            "description": random.choice(merchants),
            "amount": round(amount, 2),
            "category": category,
            "merchant_name": random.choice(merchants),
            "created_at": now
        }
        
        result = await db.db.transactions.insert_one(tx_doc)
        tx_doc["_id"] = result.inserted_id
        transactions.append(tx_doc)
    
    return {
        "message": f"Seeded {count} transactions",
        "account_id": account_id,
        "transactions": len(transactions)
    }


# ==================== Transaction Management ====================

@router.get("/transactions")
async def list_transactions(
    user_id: Optional[str] = None,
    account_id: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    limit: int = 50,
    admin: dict = Depends(require_admin)
):
    """List all transactions with filters"""
    query = {}
    
    if user_id:
        query["user_id"] = user_id
    
    if account_id:
        query["account_id"] = account_id
    
    if category:
        query["category"] = category
    
    if start_date or end_date:
        query["date"] = {}
        if start_date:
            query["date"]["$gte"] = datetime.fromisoformat(start_date)
        if end_date:
            query["date"]["$lte"] = datetime.fromisoformat(end_date)
    
    skip = (page - 1) * limit
    
    total = await db.db.transactions.count_documents(query)
    transactions = await db.db.transactions.find(query).sort("date", -1).skip(skip).limit(limit).to_list(length=limit)
    
    # Add user and account info to each transaction
    for tx in transactions:
        if "created_at" in tx and isinstance(tx["created_at"], datetime):
            tx["created_at"] = tx["created_at"].isoformat()
        if "date" in tx and isinstance(tx["date"], datetime):
            tx["date"] = tx["date"].isoformat()
    
    return {
        "transactions": transactions,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }


# ==================== Dashboard Stats ====================

@router.get("/stats")
async def get_stats(admin: dict = Depends(require_admin)):
    """Get dashboard statistics"""
    # User stats
    total_users = await db.db.users.count_documents({})
    active_users = await db.db.users.count_documents({"is_active": True})
    admin_users = await db.db.users.count_documents({"role": "admin"})
    
    # Account stats
    total_accounts = await db.db.enrolled_accounts.count_documents({})
    active_accounts = await db.db.enrolled_accounts.count_documents({"status": "active"})
    
    # Account type breakdown
    account_types = await db.db.enrolled_accounts.aggregate([
        {"$group": {"_id": "$account_type", "count": {"$sum": 1}}}
    ]).to_list(length=50)
    account_type_breakdown = {doc["_id"]: doc["count"] for doc in account_types}
    
    # Transaction stats
    total_transactions = await db.db.transactions.count_documents({})
    
    # Recent activity (last 7 days)
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent_transactions = await db.db.transactions.count_documents({"date": {"$gte": seven_days_ago}})
    
    # Pending applications
    pending_applications = await db.db.pending_applications.count_documents({"status": "pending"})
    
    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "admins": admin_users
        },
        "accounts": {
            "total": total_accounts,
            "active": active_accounts,
            "by_type": account_type_breakdown
        },
        "transactions": {
            "total": total_transactions,
            "recent_7_days": recent_transactions
        },
        "applications": {
            "pending": pending_applications
        }
    }