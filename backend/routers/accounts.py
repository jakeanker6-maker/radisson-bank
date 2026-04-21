from fastapi import APIRouter, HTTPException, Request
from datetime import datetime, timezone
from bson import ObjectId
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from database import db

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


# Suite service availability mapping
# Key: suite_id, Value: dict of service_type -> allowed (True/False or "secured" for credit cards)
SUITE_SERVICES = {
    "radisson-one": {
        "checking": True,
        "savings": True,
        "credit_card": True,
        "personal_loan": True,
        "auto_loan": True,
        "mortgage": True,
        "heloc": False,
    },
    "radisson-confidence": {
        "checking": True,
        "savings": True,
        "credit_card": "secured",  # Only secured credit cards
        "personal_loan": False,
        "auto_loan": False,
        "mortgage": False,
        "heloc": False,
    },
    "radisson-premier": {
        "checking": True,
        "savings": True,
        "credit_card": True,
        "personal_loan": True,
        "auto_loan": True,
        "mortgage": True,
        "heloc": True,
    },
}

# API key names match enrolled_services keys
SERVICE_TYPE_TO_KEY = {
    "checking": "checking",
    "savings": "savings",
    "credit-card": "credit_cards",
    "personal-loan": "loans",
    "auto-loan": "loans",
    "mortgage": "mortgages",
    "heloc": "heloc",
}


# Request models
class TransferFundsRequest(BaseModel):
    from_account_id: str
    to_account_id: str
    amount: float


class AddServiceRequest(BaseModel):
    service_type: str  # checking, savings, credit-card, personal-loan, auto-loan, mortgage, heloc


async def get_current_user_id(request: Request) -> str:
    """Get current user ID from session cookie."""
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


def find_account_in_enrolled_services(enrolled_services: Dict[str, List], account_id: str) -> tuple:
    """Find account by ID across all enrolled service arrays.
    
    Returns: (service_type, account_dict)
    """
    service_arrays = ["checking", "savings", "credit_cards", "loans", "mortgages", "heloc"]
    
    for service_type in service_arrays:
        services = enrolled_services.get(service_type, [])
        for service in services:
            if service.get("id") == account_id:
                return service_type, service
    
    return None, None


def get_user_suite(enrolled_services: Dict[str, List]) -> Optional[str]:
    """Determine user's suite from their checking account."""
    checking_accounts = enrolled_services.get("checking", [])
    for account in checking_accounts:
        if account.get("status") in ("active", "closing"):
            # Try to derive suite from product name
            product = account.get("type", "")
            if "Radisson One" in product:
                return "radisson-one"
            elif "Radisson Confidence" in product:
                return "radisson-confidence"
            elif "Radisson Premier" in product:
                return "radisson-premier"
    return None


@router.get("/{account_id}")
async def get_account_details(account_id: str, request: Request):
    """Get account details by ID."""
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    enrolled_services = user.get("enrolled_services", {})
    service_type, account = find_account_in_enrolled_services(enrolled_services, account_id)
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return {
        "id": account.get("id"),
        "service_type": service_type,
        "account_type": account.get("type"),
        "account_number": account.get("account_number"),
        "card_number": account.get("card_number"),
        "status": account.get("status"),
        "balance": account.get("balance", 0),
        "opened_date": account.get("opened_date"),
        "features": account.get("features", {}),
    }


@router.post("/transfer")
async def transfer_funds(transfer: TransferFundsRequest, request: Request):
    """Transfer funds between user's accounts."""
    user_id = await get_current_user_id(request)
    
    # Validate amount
    if transfer.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    enrolled_services = user.get("enrolled_services", {})
    
    # Find source and destination accounts
    from_type, from_account = find_account_in_enrolled_services(enrolled_services, transfer.from_account_id)
    to_type, to_account = find_account_in_enrolled_services(enrolled_services, transfer.to_account_id)
    
    if not from_account:
        raise HTTPException(status_code=404, detail="Source account not found")
    
    if not to_account:
        raise HTTPException(status_code=404, detail="Destination account not found")
    
    # Validate sufficient balance
    from_balance = from_account.get("balance", 0)
    if from_balance < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Update balances atomically
    # Determine which arrays to update
    from_array = f"enrolled_services.{from_type}"
    to_array = f"enrolled_services.{to_type}"
    
    # Update source account (subtract)
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{from_array}.id": transfer.from_account_id},
        {"$set": {f"{from_array}.$.balance": from_balance - transfer.amount}}
    )
    
    # Update destination account (add)
    to_balance = to_account.get("balance", 0)
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{to_array}.id": transfer.to_account_id},
        {"$set": {f"{to_array}.$.balance": to_balance + transfer.amount}}
    )
    
    return {
        "message": "Transfer successful",
        "from_account_id": transfer.from_account_id,
        "to_account_id": transfer.to_account_id,
        "amount": transfer.amount,
        "from_balance": from_balance - transfer.amount,
        "to_balance": to_balance + transfer.amount,
    }


@router.post("/{account_id}/close")
async def close_account(account_id: str, request: Request):
    """Request account closure. Changes status to 'closing'."""
    user_id = await get_current_user_id(request)
    
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    enrolled_services = user.get("enrolled_services", {})
    service_type, account = find_account_in_enrolled_services(enrolled_services, account_id)
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    current_status = account.get("status")
    
    if current_status == "closed":
        raise HTTPException(status_code=400, detail="Account is already closed")
    
    if current_status == "closing":
        raise HTTPException(status_code=400, detail="Account is already closing")
    
    # Cannot close checking account if it's the only account (user would have no access)
    checking_accounts = enrolled_services.get("checking", [])
    if service_type == "checking" and len(checking_accounts) == 1:
        raise HTTPException(status_code=400, detail="Cannot close primary checking account")
    
    # Update status to closing
    service_array = f"enrolled_services.{service_type}"
    await db.db.users.update_one(
        {"_id": ObjectId(user_id), f"{service_array}.id": account_id},
        {"$set": {f"{service_array}.$.status": "closing"}}
    )
    
    return {
        "message": "Account closure requested",
        "account_id": account_id,
        "status": "closing",
        "note": "Account will be closed after pending transactions clear"
    }


@router.post("/{account_id}/add-service")
async def add_service(account_id: str, service_req: AddServiceRequest, request: Request):
    """Add a linked service to existing account suite."""
    user_id = await get_current_user_id(request)
    
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    enrolled_services = user.get("enrolled_services", {})
    
    # Verify the primary account exists
    service_type, account = find_account_in_enrolled_services(enrolled_services, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Get user's suite
    user_suite = get_user_suite(enrolled_services)
    if not user_suite:
        raise HTTPException(status_code=400, detail="Cannot determine account suite")
    
    # Validate service is available for this suite
    service_type_to_add = service_req.service_type
    
    if user_suite not in SUITE_SERVICES:
        raise HTTPException(status_code=400, detail=f"Suite {user_suite} not found")
    
    if service_type_to_add not in SUITE_SERVICES[user_suite]:
        raise HTTPException(status_code=400, detail=f"Service {service_type_to_add} is not available")
    
    allowed = SUITE_SERVICES[user_suite].get(service_type_to_add)
    if not allowed:
        raise HTTPException(status_code=400, detail=f"Service {service_type_to_add} is not available for {user_suite} suite")
    
    # Check if already enrolled in this service type
    service_key = SERVICE_TYPE_TO_KEY.get(service_type_to_add)
    if service_key:
        existing = enrolled_services.get(service_key, [])
        for svc in existing:
            if svc.get("status") in ("active", "closing"):
                raise HTTPException(status_code=400, detail=f"Already enrolled in {service_type_to_add}")
    
    # Create pending application
    app_id = f"app_{service_type_to_add}_{ObjectId()}"
    suite_display = user_suite.replace('-', ' ').title()
    service_display = service_type_to_add.replace('-', ' ').title()
    
    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": service_type_to_add,
        "product": f"{suite_display} {service_display}",
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["product_selection"],
        "data": {"suite": user_suite, "linked_to_account": account_id}
    }
    
    await db.db.pending_applications.insert_one(app_doc)
    
    return {
        "message": "Service application submitted",
        "application_id": app_id,
        "service_type": service_type_to_add,
        "suite": user_suite,
    }