from fastapi import APIRouter, HTTPException, Request
from datetime import datetime, timezone
from bson import ObjectId

from database import db

router = APIRouter(prefix="/api/services", tags=["services"])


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


@router.get("/my-services")
async def get_my_services(request: Request):
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    
    enrolled_services = user.get("enrolled_services", {}) if user else {}
    
    return {
        "checking": enrolled_services.get("checking", []),
        "savings": enrolled_services.get("savings", []),
        "credit_cards": enrolled_services.get("credit_cards", []),
        "loans": enrolled_services.get("loans", []),
        "mortgages": enrolled_services.get("mortgages", []),
        "heloc": enrolled_services.get("heloc", []),
        "digital_banking": enrolled_services.get("digital_banking", {})
    }


@router.get("/pending-applications")
async def get_pending_applications(request: Request):
    user_id = await get_current_user_id(request)
    apps = await db.db.pending_applications.find({"user_id": user_id}).to_list(100)
    return {"applications": apps}


@router.get("/{service_type}/{service_id}")
async def get_service_detail(service_type: str, service_id: str, request: Request):
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    enrolled_services = user.get("enrolled_services", {})
    
    service_map = {
        "checking": "checking",
        "savings": "savings",
        "credit_cards": "credit_cards",
        "loans": "loans",
        "mortgages": "mortgages",
        "heloc": "heloc"
    }
    
    collection = service_map.get(service_type)
    if not collection:
        raise HTTPException(status_code=400, detail="Invalid service type")
    
    services = enrolled_services.get(collection, [])
    for service in services:
        if service.get("id") == service_id:
            return service
    
    raise HTTPException(status_code=404, detail="Service not found")