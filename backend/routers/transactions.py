from fastapi import APIRouter, HTTPException, Request, Query
from datetime import datetime, timezone, timedelta
from typing import Optional, List
import random

from database import db
from schemas import TRANSACTION_CATEGORIES
from bson import ObjectId

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


async def get_current_user_id(request: Request) -> str:
    """Get current authenticated user ID from session."""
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


@router.get("")
async def get_transactions(
    request: Request,
    account_id: Optional[str] = Query(None, description="Filter by account"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_amount: Optional[float] = Query(None, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, description="Maximum amount"),
    search: Optional[str] = Query(None, description="Search description/merchant"),
    sort: Optional[str] = Query("date_desc", description="Sort: date_desc, date_asc, amount_desc, amount_asc"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page")
):
    """List transactions with filters and pagination."""
    user_id = await get_current_user_id(request)
    
    # Build query
    query = {"user_id": user_id}
    
    if account_id:
        query["account_id"] = account_id
    
    if start_date:
        query.setdefault("date", {})
        query["date"]["$gte"] = datetime.fromisoformat(start_date)
    
    if end_date:
        query.setdefault("date", {})
        query["date"]["$lte"] = datetime.fromisoformat(end_date)
    
    if category:
        query["category"] = category
    
    if min_amount is not None or max_amount is not None:
        query.setdefault("amount", {})
        if min_amount is not None:
            query["amount"]["$gte"] = min_amount
        if max_amount is not None:
            query["amount"]["$lte"] = max_amount
    
    if search:
        query["$or"] = [
            {"description": {"$regex": search, "$options": "i"}},
            {"merchant_name": {"$regex": search, "$options": "i"}}
        ]
    
    # Build sort
    sort_map = {
        "date_desc": [("date", -1)],
        "date_asc": [("date", 1)],
        "amount_desc": [("amount", -1)],
        "amount_asc": [("amount", 1)]
    }
    sort_key = sort_map.get(sort, [("date", -1)])
    
    # Execute query
    skip = (page - 1) * limit
    cursor = db.db.transactions.find(query).sort(sort_key).skip(skip).limit(limit)
    transactions = await cursor.to_list(length=limit)
    
    # Get total
    total = await db.db.transactions.count_documents(query)
    
    return {
        "transactions": [
            {
                "id": t["id"],
                "account_id": t["account_id"],
                "date": t["date"].isoformat(),
                "description": t["description"],
                "amount": t["amount"],
                "category": t["category"],
                "merchant_name": t.get("merchant_name")
            }
            for t in transactions
        ],
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }


@router.get("/charts")
async def get_transaction_charts(
    request: Request,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """Get aggregated data for charts."""
    user_id = await get_current_user_id(request)
    
    # Build date range
    date_query = {}
    if start_date:
        date_query["$gte"] = datetime.fromisoformat(start_date)
    else:
        date_query["$gte"] = datetime.now(timezone.utc) - timedelta(days=180)
    
    if end_date:
        date_query["$lte"] = datetime.fromisoformat(end_date)
    
    # Spending by category (expenses only, negative amounts)
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "date": date_query,
                "amount": {"$lt": 0}
            }
        },
        {
            "$group": {
                "_id": "$category",
                "total": {"$sum": {"$abs": "$amount"}}
            }
        }
    ]
    category_results = await db.db.transactions.aggregate(pipeline).to_list(length=100)
    spending_by_category = {r["_id"]: round(r["total"], 2) for r in category_results}
    
    # Monthly trends
    pipeline = [
        {"$match": {"user_id": user_id, "date": date_query}},
        {
            "$group": {
                "_id": {
                    "$dateToString": {"format": "%Y-%m", "date": "$date"}
                },
                "income": {
                    "$sum": {"$cond": [{"$gt": ["$amount", 0]}, "$amount", 0]}
                },
                "expenses": {
                    "$sum": {"$cond": [{"$lt": ["$amount", 0]}, {"$abs": "$amount"}, 0]}
                }
            }
        },
        {"$sort": {"_id": 1}}
    ]
    trends_results = await db.db.transactions.aggregate(pipeline).to_list(length=100)
    monthly_trends = [
        {
            "month": r["_id"],
            "income": round(r["income"], 2),
            "expenses": round(r["expenses"], 2)
        }
        for r in trends_results
    ]
    
    # Income vs expenses totals
    income_total = sum(t["income"] for t in monthly_trends)
    expenses_total = sum(t["expenses"] for t in monthly_trends)
    
    return {
        "spending_by_category": spending_by_category,
        "monthly_trends": monthly_trends,
        "income_vs_expenses": {
            "income": round(income_total, 2),
            "expenses": round(expenses_total, 2)
        }
    }


@router.get("/analytics")
async def get_transaction_analytics(request: Request):
    """Get analytics data."""
    user_id = await get_current_user_id(request)
    
    # Last 90 days default
    date_cutoff = datetime.now(timezone.utc) - timedelta(days=90)
    
    # Top spending categories
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "date": {"$gte": date_cutoff},
                "amount": {"$lt": 0}
            }
        },
        {"$group": {"_id": "$category", "total": {"$sum": {"$abs": "$amount"}}}},
        {"$sort": {"total": -1}},
        {"$limit": 5}
    ]
    top_categories = await db.db.transactions.aggregate(pipeline).to_list(length=5)
    top_spending_categories = [
        {"category": r["_id"], "total": round(r["total"], 2)}
        for r in top_categories
    ]
    
    # Top merchants
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "date": {"$gte": date_cutoff},
                "amount": {"$lt": 0},
                "merchant_name": {"$ne": None}
            }
        },
        {"$group": {"_id": "$merchant_name", "total": {"$sum": {"$abs": "$amount"}}}},
        {"$sort": {"total": -1}},
        {"$limit": 5}
    ]
    top_merchants = await db.db.transactions.aggregate(pipeline).to_list(length=5)
    top_merchants_list = [
        {"merchant": r["_id"], "total": round(r["total"], 2)}
        for r in top_merchants
    ]
    
    # Budget vs actual (example: $2000 budget)
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "date": {"$gte": date_cutoff},
                "amount": {"$lt": 0}
            }
        },
        {"$group": {"_id": None, "total": {"$sum": {"$abs": "$amount"}}}}
    ]
    budget_result = await db.db.transactions.aggregate(pipeline).to_list(length=1)
    actual = budget_result[0]["total"] if budget_result else 0
    budget = 2000  # Example budget
    
    # Average daily spending
    days_span = 90
    average_daily = round(actual / days_span, 2) if days_span > 0 else 0
    
    return {
        "top_spending_categories": top_spending_categories,
        "top_merchants": top_merchants_list,
        "budget_vs_actual": {"budget": budget, "actual": round(actual, 2)},
        "average_daily_spending": average_daily
    }


async def seed_transactions(user_id: str, account_ids: List[str]):
    """Seed sample transactions for demo purposes."""
    # Check if transactions already exist
    existing = await db.db.transactions.find({"user_id": user_id}).to_list(length=1)
    if existing:
        return  # Already seeded
    
    merchants = {
        "shopping": ["Amazon", "Target", "Walmart", "Best Buy"],
        "groceries": ["Kroger", "Whole Foods", "Safeway", "Publix"],
        "entertainment": ["Netflix", "Spotify", "AMC Theaters"],
        "dining": ["Chipotle", "McDonald's", "Starbucks", "Olive Garden"],
        "travel": ["Uber", "Delta Airlines", "Marriott"],
        "bills": ["Electric Company", "Water Utility", "Internet Provider"],
        "other": ["Various", "Cash Withdrawal", "ATM"]
    }
    
    transactions = []
    base_date = datetime.now(timezone.utc) - timedelta(days=180)
    
    # Generate 180 days of transactions
    for day_offset in range(180):
        # 1-3 transactions per day
        num_transactions = random.randint(1, 3)
        
        for _ in range(num_transactions):
            # Mostly expenses (debit), occasionally income
            is_income = random.random() < 0.1  # 10% income
            
            if is_income:
                category = "income"
                amount = random.uniform(1000, 5000)
                description = "Direct Deposit - Payroll"
                merchant = "Employer"
            else:
                # Expense
                categories = [c for c in TRANSACTION_CATEGORIES if c != "income"]
                category = random.choice(categories)
                amount = -random.uniform(5, 300)  # Negative for expense
                merchant_list = merchants.get(category, merchants["other"])
                merchant = random.choice(merchant_list)
                description = f"Purchase at {merchant}"
            
            transaction_date = base_date + timedelta(
                days=day_offset,
                hours=random.randint(8, 20),
                minutes=random.randint(0, 59)
            )
            
            tx = {
                "id": str(ObjectId()),
                "user_id": user_id,
                "account_id": random.choice(account_ids) if account_ids else "RAD0000001",
                "date": transaction_date,
                "description": description,
                "amount": round(amount, 2),
                "category": category,
                "merchant_name": merchant if not is_income else None,
                "created_at": datetime.now(timezone.utc)
            }
            transactions.append(tx)
    
    if transactions:
        await db.db.transactions.insert_many(transactions)


async def initialize_transactions(user_id: str):
    """Initialize transactions for a user on first load."""
    # Check if user has enrolled accounts
    accounts = await db.db.enrolled_accounts.find({"user_id": user_id}).to_list(length=10)
    
    if accounts:
        account_ids = [a["account_number"] for a in accounts]
    else:
        # Create default account for demo
        account_ids = ["RAD0000001"]
    
    await seed_transactions(user_id, account_ids)