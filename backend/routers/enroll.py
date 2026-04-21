from fastapi import APIRouter, HTTPException, Request
from datetime import datetime, timezone
from bson import ObjectId
import secrets

from database import db
from models import (
    CheckingEnrollment, SavingsEnrollment, CreditCardEnrollment,
    PersonalLoanEnrollment, AutoLoanEnrollment, MortgageEnrollment, HELOCEnrollment
)

router = APIRouter(prefix="/api/enroll", tags=["enrollment"])


async def get_current_user_id(request: Request) -> str:
    from fastapi import HTTPException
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


@router.post("/checking")
async def enroll_checking(enrollment: CheckingEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_chk_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "checking",
        "product": enrollment.type,
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["product_selection"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.post("/savings")
async def enroll_savings(enrollment: SavingsEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_sav_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "savings",
        "product": enrollment.type,
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["product_selection"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.post("/credit-card")
async def enroll_credit_card(enrollment: CreditCardEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_cc_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "credit_card",
        "product": enrollment.type,
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["product_selection"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.post("/personal-loan")
async def enroll_personal_loan(enrollment: PersonalLoanEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_pl_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "personal_loan",
        "product": "Personal Loan",
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["purpose", "amount"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.post("/auto-loan")
async def enroll_auto_loan(enrollment: AutoLoanEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_al_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "auto_loan",
        "product": f"{enrollment.vehicle_type.title()} Auto Loan",
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["vehicle_info"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.post("/mortgage")
async def enroll_mortgage(enrollment: MortgageEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_mtg_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "mortgage",
        "product": f"{enrollment.type} Mortgage",
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["loan_type"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.post("/heloc")
async def enroll_heloc(enrollment: HELOCEnrollment, request: Request):
    user_id = await get_current_user_id(request)
    app_id = f"app_heloc_{ObjectId()}"

    app_doc = {
        "id": app_id,
        "user_id": user_id,
        "service_type": "heloc",
        "product": "Home Equity Line of Credit",
        "status": "pending_review",
        "submitted_date": datetime.now(timezone.utc),
        "steps_completed": ["property_info"],
        "data": enrollment.model_dump()
    }

    await db.db.pending_applications.insert_one(app_doc)
    return {"application_id": app_id, "status": "pending_review", "message": "Application submitted for review"}


@router.get("/applications")
async def get_applications(request: Request):
    user_id = await get_current_user_id(request)
    apps = await db.db.pending_applications.find({"user_id": user_id}).to_list(100)
    return {"applications": apps}


@router.get("/applications/{app_id}")
async def get_application_detail(app_id: str, request: Request):
    user_id = await get_current_user_id(request)
    app = await db.db.pending_applications.find_one({"id": app_id, "user_id": user_id})
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.post("/simulate-approval/{app_id}")
async def simulate_approval(app_id: str, request: Request):
    """Simulate application approval for demo purposes"""
    user_id = await get_current_user_id(request)
    
    app = await db.db.pending_applications.find_one({"id": app_id, "user_id": user_id})
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    now = datetime.now(timezone.utc)
    
    # Generate random account/card number
    def gen_num(length=4):
        return ''.join([str(secrets.randbelow(10)) for _ in range(length)])
    
    # Create enrolled service based on type
    if app["service_type"] == "checking":
        enrolled = {
            "id": f"svc_chk_{ObjectId()}",
            "type": app["product"],
            "account_number": f"****{gen_num()}",
            "status": "active",
            "opened_date": now,
            "balance": app["data"].get("initial_deposit", 0),
            "features": {"overdraft_protection": app["data"].get("overdraft_protection", False)}
        }
        await db.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$push": {"enrolled_services.checking": enrolled}}
        )
    
    elif app["service_type"] == "savings":
        enrolled = {
            "id": f"svc_sav_{ObjectId()}",
            "type": app["product"],
            "account_number": f"****{gen_num()}",
            "status": "active",
            "opened_date": now,
            "balance": app["data"].get("initial_deposit", 0),
            "apy": 0.01
        }
        await db.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$push": {"enrolled_services.savings": enrolled}}
        )
    
    elif app["service_type"] == "credit_card":
        enrolled = {
            "id": f"svc_cc_{ObjectId()}",
            "type": app["product"],
            "card_number": f"****{gen_num()}{gen_num()}",
            "status": "active",
            "opened_date": now,
            "balance": 0,
            "credit_limit": app["data"].get("credit_limit_requested", 5000),
            "apr": 19.99
        }
        await db.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$push": {"enrolled_services.credit_cards": enrolled}}
        )
    
    elif app["service_type"] == "personal_loan":
        amount = app["data"].get("amount", 10000)
        enrolled = {
            "id": f"svc_loan_{ObjectId()}",
            "type": "Personal Loan",
            "status": "active",
            "opened_date": now,
            "original_amount": amount,
            "current_balance": amount,
            "monthly_payment": round(amount / app["data"].get("term_months", 36), 2),
            "apr": 12.99,
            "term_months": app["data"].get("term_months", 36)
        }
        await db.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$push": {"enrolled_services.loans": enrolled}}
        )
    
    # Update application status
    await db.db.pending_applications.update_one(
        {"id": app_id},
        {"$set": {"status": "approved"}}
    )
    
    return {"message": "Application approved", "enrolled_service": enrolled}