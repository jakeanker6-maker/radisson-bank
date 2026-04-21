from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from dashboard import get_mock_user_data

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/dashboard/home", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    """Serve the dashboard home/overview view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "dashboard_home.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "home",
            "title": "Dashboard",
            "accounts": user_data["accounts"],
            "transactions": user_data["transactions"],
            "alerts": user_data["alerts"],
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


@router.get("/dashboard/personal", response_class=HTMLResponse)
async def dashboard_personal(request: Request):
    """Serve the personal banking view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "view_personal.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "personal",
            "title": "Personal Banking",
            "accounts": user_data["accounts"],
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


@router.get("/dashboard/business", response_class=HTMLResponse)
async def dashboard_business(request: Request):
    """Serve the business banking view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "view_business.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "business",
            "title": "Business Banking",
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


@router.get("/dashboard/digital", response_class=HTMLResponse)
async def dashboard_digital(request: Request):
    """Serve the digital banking view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "view_digital.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "digital",
            "title": "Digital Banking",
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


@router.get("/dashboard/bills", response_class=HTMLResponse)
async def dashboard_bills(request: Request):
    """Serve the bills payment view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "view_bills.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "bills",
            "title": "Pay Bills",
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


@router.get("/dashboard/lifestyle", response_class=HTMLResponse)
async def dashboard_lifestyle(request: Request):
    """Serve the lifestyle services view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "view_lifestyle.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "lifestyle",
            "title": "Lifestyle & Finance",
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


@router.get("/dashboard/support", response_class=HTMLResponse)
async def dashboard_support(request: Request):
    """Serve the support services view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse(
        "view_support.html",
        {
            "request": request,
            "user": user_data["user"],
            "active_view": "support",
            "title": "Support",
            "services": user_data["services"],
            "service_details": user_data["service_details"],
            "regulatory": user_data["regulatory"]
        }
    )


# Enrollment wizard routes
@router.get("/enroll/checking", response_class=HTMLResponse)
async def enroll_checking(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("enroll/checking.html", {
        "request": request,
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })

@router.get("/enroll/savings", response_class=HTMLResponse)
async def enroll_savings(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("enroll/savings.html", {
        "request": request,
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })

@router.get("/enroll/credit-card", response_class=HTMLResponse)
async def enroll_credit_card(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("enroll/credit-card.html", {
        "request": request,
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })

@router.get("/enroll/personal-loan", response_class=HTMLResponse)
async def enroll_personal_loan(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("enroll/personal-loan.html", {
        "request": request,
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })

@router.get("/enroll/auto-loan", response_class=HTMLResponse)
async def enroll_auto_loan(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("enroll/auto-loan.html", {
        "request": request,
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })

@router.get("/enroll/mortgage", response_class=HTMLResponse)
async def enroll_mortgage(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("enroll/mortgage.html", {
        "request": request,
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })

# My Services Dashboard
@router.get("/my-services", response_class=HTMLResponse)
async def my_services(request: Request):
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/my-services.html", {
        "request": request,
        "active_view": "my-services",
        "user": user_data["user"],
        "services": user_data.get("enrolled_services", {}),
        "pending_applications": user_data.get("pending_applications", []),
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })


# My Accounts Dashboard
@router.get("/my-accounts", response_class=HTMLResponse)
async def my_accounts(request: Request):
    """Serve the My Accounts dashboard with account cards grouped by suite."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/my-accounts.html", {
        "request": request,
        "active_view": "my-accounts",
        "title": "My Accounts",
        "user": user_data["user"],
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })


@router.get("/my-accounts/{account_id}", response_class=HTMLResponse)
async def account_detail(request: Request, account_id: str):
    """Serve the individual account detail view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/account-detail.html", {
        "request": request,
        "active_view": "my-accounts",
        "title": "Account Details",
        "user": user_data["user"],
        "account_id": account_id,
        "services": user_data["services"],
        "service_details": user_data.get("service_details", {})
    })


# Dashboard Transactions
@router.get("/dashboard/transactions", response_class=HTMLResponse)
async def dashboard_transactions(request: Request):
    """Serve the transactions view with list, charts, and analytics."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/transactions.html", {
        "request": request,
        "active_view": "transactions",
        "title": "Transaction History",
        "user": user_data["user"],
        "accounts": user_data["accounts"],
        "transactions": user_data["transactions"],
        "services": user_data["services"],
        "service_details": user_data["service_details"],
        "regulatory": user_data["regulatory"]
    })


# ==================== Admin Routes ====================

from routers.admin import get_current_admin_user
from database import db


@router.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Serve the admin dashboard overview (public access)."""
    from database import db

    # Fetch stats
    from datetime import datetime, timezone, timedelta

    total_users = await db.db.users.count_documents({})
    active_users = await db.db.users.count_documents({"is_active": True})
    total_accounts = await db.db.enrolled_accounts.count_documents({})
    active_accounts = await db.db.enrolled_accounts.count_documents({"status": "active"})

    # Get total balance from all accounts
    account_balances = await db.db.enrolled_accounts.find({}, {"balance": 1}).to_list(length=10000)
    total_balance = sum(acc.get("balance", 0) for acc in account_balances)

    # Transaction stats
    total_transactions = await db.db.transactions.count_documents({})
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent_transactions = await db.db.transactions.count_documents({"date": {"$gte": seven_days_ago}})

    # Pending applications
    pending_applications = await db.db.pending_applications.count_documents({"status": "pending"})

    stats = {
        "users": {"total": total_users, "active": active_users},
        "accounts": {"total": total_accounts, "active": active_accounts},
        "transactions": {"total": total_transactions, "recent_7_days": recent_transactions},
        "applications": {"pending": pending_applications}
    }

    return templates.TemplateResponse("admin/dashboard.html", {
        "request": request,
        "active_view": "admin",
        "title": "Admin Dashboard",
        "user": {"firstName": "Admin", "lastName": "User"},
        "stats": stats,
        "total_balance": total_balance,
        "services": {},
        "service_details": {}
    })


@router.get("/admin/users", response_class=HTMLResponse)
async def admin_users(request: Request):
    """Serve the admin users management view (public access)."""
    from database import db
    from fastapi import Query

    # Get query parameters
    search_query = request.query_params.get("search", "")
    page = int(request.query_params.get("page", 1))
    limit = 20

    # Build query
    query = {}
    if search_query:
        query["$or"] = [
            {"email": {"$regex": search_query, "$options": "i"}},
            {"first_name": {"$regex": search_query, "$options": "i"}},
            {"last_name": {"$regex": search_query, "$options": "i"}}
        ]

    skip = (page - 1) * limit
    total = await db.db.users.count_documents(query)
    users = await db.db.users.find(query).skip(skip).limit(limit).to_list(length=limit)

    # Format users for template
    user_list = []
    for user in users:
        user_list.append({
            "id": str(user["_id"]),
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "role": user.get("role", "user"),
            "created_at": user["created_at"].isoformat() if user.get("created_at") else "",
            "is_active": user.get("is_active", True)
        })

    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return templates.TemplateResponse("admin/users.html", {
        "request": request,
        "active_view": "admin-users",
        "title": "User Management",
        "user": {"firstName": "Admin", "lastName": "User"},
        "users": user_list,
        "search_query": search_query,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "services": {},
        "service_details": {}
    })


@router.get("/admin/accounts", response_class=HTMLResponse)
async def admin_accounts(request: Request):
    """Serve the admin accounts management view (public access)."""
    from database import db

    # Get accounts from users' enrolled_services

    # Get query parameters
    account_type_filter = request.query_params.get("account_type", "")
    page = int(request.query_params.get("page", 1))
    limit = 20

    # Build query
    query = {}
    if account_type_filter:
        query["account_type"] = account_type_filter

    skip = (page - 1) * limit
    total = await db.db.enrolled_accounts.count_documents(query)
    accounts = await db.db.enrolled_accounts.find(query).skip(skip).limit(limit).to_list(length=limit)

    # Get user info for each account
    account_list = []
    for account in accounts:
        # Fetch user info
        user = await db.db.users.find_one({"_id": db.ObjectId(account["user_id"])})
        user_name = f"{user['first_name']} {user['last_name']}" if user else "Unknown"
        user_email = user["email"] if user else "Unknown"

        account_list.append({
            "id": str(account["_id"]),
            "user_id": account["user_id"],
            "user_name": user_name,
            "user_email": user_email,
            "account_type": account.get("account_type", "unknown"),
            "account_number": account.get("account_number", ""),
            "balance": account.get("balance", 0),
            "status": account.get("status", "active")
        })

    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return templates.TemplateResponse("admin/accounts.html", {
        "request": request,
        "active_view": "admin-accounts",
        "title": "Account Management",
        "user": {"firstName": "Admin", "lastName": "User"},
        "accounts": account_list,
        "account_type_filter": account_type_filter,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "services": {},
        "service_details": {}
    })