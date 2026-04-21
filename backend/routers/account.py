from fastapi import APIRouter, HTTPException, Request
from datetime import datetime, timezone
from bson import ObjectId

from database import db
from models import ProfileUpdate, PreferencesUpdate, AddressCreate, AddressUpdate

router = APIRouter(prefix="/api/account", tags=["account"])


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


@router.put("/profile")
async def update_profile(profile: ProfileUpdate, request: Request):
    user_id = await get_current_user_id(request)

    update_data = {k: v for k, v in profile.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc)

    await db.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_data}
    )

    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    return {
        "first_name": user["first_name"],
        "last_name": user["last_name"],
        "phone": user.get("phone")
    }


@router.put("/preferences")
async def update_preferences(preferences: PreferencesUpdate, request: Request):
    user_id = await get_current_user_id(request)

    current = await db.db.users.find_one({"_id": ObjectId(user_id)})
    current_prefs = current.get("preferences", {})

    if preferences.language:
        current_prefs["language"] = preferences.language
    if preferences.notifications:
        current_prefs["notifications"] = preferences.notifications

    await db.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"preferences": current_prefs, "updated_at": datetime.now(timezone.utc)}}
    )

    return {"preferences": current_prefs}


@router.get("/addresses")
async def get_addresses(request: Request):
    user_id = await get_current_user_id(request)
    user = await db.db.users.find_one({"_id": ObjectId(user_id)})
    return {"addresses": user.get("addresses", [])}


@router.post("/addresses")
async def add_address(address: AddressCreate, request: Request):
    user_id = await get_current_user_id(request)

    if address.is_primary:
        await db.db.users.update_many(
            {"_id": ObjectId(user_id), "addresses.is_primary": True},
            {"$set": {"addresses.$.is_primary": False}}
        )

    address_dict = address.model_dump()
    address_dict["id"] = str(ObjectId())

    await db.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$push": {"addresses": address_dict}, "$set": {"updated_at": datetime.now(timezone.utc)}}
    )

    return {"address": address_dict, "message": "Address added"}


@router.put("/addresses/{address_id}")
async def update_address(address_id: str, address: AddressUpdate, request: Request):
    user_id = await get_current_user_id(request)

    update_data = {k: v for k, v in address.model_dump().items() if v is not None}

    if update_data.get("is_primary"):
        await db.db.users.update_many(
            {"_id": ObjectId(user_id), "addresses.is_primary": True},
            {"$set": {"addresses.$.is_primary": False}}
        )

    for key, value in update_data.items():
        await db.db.users.update_one(
            {"_id": ObjectId(user_id), "addresses.id": address_id},
            {"$set": {f"addresses.$.{key}": value}}
        )

    await db.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"updated_at": datetime.now(timezone.utc)}}
    )

    return {"message": "Address updated"}


@router.delete("/addresses/{address_id}")
async def delete_address(address_id: str, request: Request):
    user_id = await get_current_user_id(request)

    await db.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$pull": {"addresses": {"id": address_id}}, "$set": {"updated_at": datetime.now(timezone.utc)}}
    )

    return {"message": "Address deleted"}