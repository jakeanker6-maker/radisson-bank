from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from datetime import datetime
from bson import ObjectId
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


# ==================== Transfers Routes ====================

@router.get("/dashboard/transfers/domestic", response_class=HTMLResponse)
async def dashboard_transfers_domestic(request: Request):
    """Serve the domestic transfer view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/transfers/domestic.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "transfers",
        "title": "Domestic Transfer",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/transfers/foreign", response_class=HTMLResponse)
async def dashboard_transfers_foreign(request: Request):
    """Serve the foreign transfer view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/transfers/foreign.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "transfers",
        "title": "Foreign Transfer",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


# ==================== Loans Routes ====================

@router.get("/dashboard/loans/request", response_class=HTMLResponse)
async def dashboard_loans_request(request: Request):
    """Serve the loan request view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/loans/request.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "loans",
        "title": "Request Loan",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/loans/track", response_class=HTMLResponse)
async def dashboard_loans_track(request: Request):
    """Serve the loan tracking view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/loans/track.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "loans",
        "title": "Track Loans",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


# ==================== Credit Cards Route ====================

@router.get("/dashboard/credit-cards", response_class=HTMLResponse)
async def dashboard_credit_cards(request: Request):
    """Serve the credit cards view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/credit-cards.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "credit-cards",
        "title": "Credit Cards",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


# ==================== Payments Routes ====================

@router.get("/dashboard/payments/bills", response_class=HTMLResponse)
async def dashboard_payments_bills(request: Request):
    """Serve the bill payment view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/payments/bills.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "payments",
        "title": "Pay Bills",
        "accounts": user_data["accounts"],
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/payments/zelle", response_class=HTMLResponse)
async def dashboard_payments_zelle(request: Request):
    """Serve the Zelle informational view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/payments/zelle.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "payments",
        "title": "Zelle",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
    })


@router.get("/dashboard/payments/cashapp", response_class=HTMLResponse)
async def dashboard_payments_cashapp(request: Request):
    """Serve the CashApp informational view."""
    user_data = get_mock_user_data()
    return templates.TemplateResponse("dashboard/payments/cashapp.html", {
        "request": request,
        "user": user_data["user"],
        "active_view": "payments",
        "title": "CashApp",
        "services": user_data["services"],
        "service_details": user_data["service_details"]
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
        user = await db.db.users.find_one({"_id": ObjectId(account["user_id"])})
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


# ==================== Admin Login ====================

@router.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    """Serve the admin login page."""
    return templates.TemplateResponse("admin/login.html", {
        "request": request
    })


@router.post("/api/admin/auth/login")
async def admin_login_api(request: Request):
    """Admin login API endpoint."""
    from database import db
    from auth import verify_password, generate_session_id, create_expiry_time
    from datetime import datetime, timezone

    body = await request.json()
    email = body.get("email")
    password = body.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")

    user = await db.db.users.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    if not user.get("is_active", True):
        raise HTTPException(status_code=403, detail="Account is deactivated")

    # Create session
    session_id = generate_session_id()
    session_doc = {
        "session_id": session_id,
        "user_id": str(user["_id"]),
        "created_at": datetime.now(timezone.utc),
        "expires_at": create_expiry_time(24),
        "ip_address": request.client.host if request.client else "unknown",
        "user_agent": request.headers.get("user-agent", "unknown")
    }
    await db.db.sessions.insert_one(session_doc)

    from fastapi.responses import JSONResponse
    response = JSONResponse(content={
        "message": "Login successful",
        "user": {
            "id": str(user["_id"]),
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "role": user.get("role", "user")
        }
    })
    response.set_cookie(key="session_id", value=session_id, httponly=True, max_age=86400)
    return response


# ==================== Client Management Routes ====================

@router.get("/admin/clients", response_class=HTMLResponse)
async def admin_clients(request: Request):
    """Serve the client management view."""
    from database import db

    search_query = request.query_params.get("search", "")
    page = int(request.query_params.get("page", 1))
    limit = 20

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

    # Check if otp_codes collection exists
    collections = await db.db.list_collection_names()
    has_otp = "otp_codes" in collections

    user_list = []
    for user in users:
        uid = str(user["_id"])
        # Get enrolled accounts for balance display
        accounts = await db.db.enrolled_accounts.find({"user_id": uid}).to_list(length=100)
        account_summary = []
        total_balance = 0
        for acc in accounts:
            bal = acc.get("balance", 0)
            total_balance += bal
            account_summary.append({
                "type": acc.get("account_type", "unknown"),
                "name": acc.get("product_name", acc.get("account_type", "Account")),
                "number": acc.get("account_number", "N/A"),
                "balance": bal,
                "status": acc.get("status", "active")
            })

        # Check 2FA/OTP status
        otp_doc = None
        if has_otp:
            otp_doc = await db.db.otp_codes.find_one(
                {"user_id": uid},
                sort=[("created_at", -1)]
            )

        user_list.append({
            "id": uid,
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "phone": user.get("phone", ""),
            "role": user.get("role", "user"),
            "created_at": user["created_at"].isoformat() if user.get("created_at") else "",
            "is_active": user.get("is_active", True),
            "is_restricted": user.get("is_restricted", False),
            "password_set": bool(user.get("password_hash")),
            "two_fa_enabled": user.get("two_fa_enabled", False),
            "two_fa_last_otp": otp_doc.get("code", "N/A") if otp_doc else None,
            "two_fa_last_otp_time": otp_doc["created_at"].isoformat() if otp_doc and otp_doc.get("created_at") else None,
            "accounts": account_summary,
            "total_balance": total_balance
        })

    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return templates.TemplateResponse("admin/clients.html", {
        "request": request,
        "active_view": "admin-clients",
        "title": "Client Management",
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


@router.get("/admin/clients/add", response_class=HTMLResponse)
async def admin_add_client(request: Request):
    """Serve the add client form."""
    return templates.TemplateResponse("admin/add_client.html", {
        "request": request,
        "active_view": "admin-clients",
        "title": "Add Client",
        "user": {"firstName": "Admin", "lastName": "User"},
        "services": {},
        "service_details": {}
    })


@router.get("/admin/clients/{client_id}", response_class=HTMLResponse)
async def admin_client_detail(request: Request, client_id: str):
    """Serve the client detail view."""
    from database import db
    from bson import ObjectId

    try:
        user = await db.db.users.find_one({"_id": ObjectId(client_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid client ID")

    if not user:
        raise HTTPException(status_code=404, detail="Client not found")

    # Get enrolled accounts
    accounts = await db.db.enrolled_accounts.find({"user_id": client_id}).to_list(length=100)

    # Get recent transactions
    transactions = await db.db.transactions.find({"user_id": client_id}).sort("date", -1).limit(20).to_list(length=20)
    for tx in transactions:
        if isinstance(tx.get("date"), datetime):
            tx["date"] = tx["date"].isoformat()
        if isinstance(tx.get("created_at"), datetime):
            tx["created_at"] = tx["created_at"].isoformat()

    # Get pending applications
    applications = await db.db.pending_applications.find({"user_id": client_id}).to_list(length=50)

    client_data = {
        "id": str(user["_id"]),
        "email": user["email"],
        "first_name": user["first_name"],
        "last_name": user["last_name"],
        "phone": user.get("phone"),
        "role": user.get("role", "user"),
        "created_at": user["created_at"].isoformat() if user.get("created_at") else "",
        "is_active": user.get("is_active", True),
        "preferences": user.get("preferences", {}),
        "addresses": user.get("addresses", []),
        "enrolled_accounts": accounts,
        "pending_applications": applications
    }

    return templates.TemplateResponse("admin/client_detail.html", {
        "request": request,
        "active_view": "admin-clients",
        "title": f"Client: {user['first_name']} {user['last_name']}",
        "user": {"firstName": "Admin", "lastName": "User"},
        "client": client_data,
        "client_accounts": accounts,
        "client_transactions": transactions,
        "services": {},
        "service_details": {}
    })


# ==================== Credit / Debit Routes ====================

@router.get("/admin/credit", response_class=HTMLResponse)
async def admin_credit_page(request: Request):
    """Serve the credit account page."""
    return templates.TemplateResponse("admin/credit.html", {
        "request": request,
        "active_view": "admin-credit",
        "title": "Credit Account",
        "user": {"firstName": "Admin", "lastName": "User"},
        "services": {},
        "service_details": {}
    })


@router.get("/admin/debit", response_class=HTMLResponse)
async def admin_debit_page(request: Request):
    """Serve the debit account page."""
    return templates.TemplateResponse("admin/debit.html", {
        "request": request,
        "active_view": "admin-debit",
        "title": "Debit Account",
        "user": {"firstName": "Admin", "lastName": "User"},
        "services": {},
        "service_details": {}
    })


# ==================== Transfer Management Routes ====================

@router.get("/admin/client-transfers", response_class=HTMLResponse)
async def admin_client_transfers_page(request: Request):
    """Serve the client transfers management page."""
    from database import db
    from datetime import datetime, timezone

    page = int(request.query_params.get("page", 1))
    limit = 20

    query = {"source": "client"}
    skip = (page - 1) * limit
    total = await db.db.wire_transfers.count_documents(query)
    transfers = await db.db.wire_transfers.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)

    transfer_list = []
    for t in transfers:
        user = await db.db.users.find_one({"_id": ObjectId(t["user_id"])}) if t.get("user_id") else None
        transfer_list.append({
            "id": str(t.get("_id", "")),
            "transfer_id": t.get("transfer_id", ""),
            "type": t.get("type", ""),
            "from_account_id": t.get("from_account_id", ""),
            "to_account_id": t.get("to_account_id", ""),
            "amount": t.get("amount", 0),
            "description": t.get("description", ""),
            "status": t.get("status", ""),
            "user_name": f"{user['first_name']} {user['last_name']}" if user else "Unknown",
            "user_email": user["email"] if user else "Unknown",
            "created_at": t["created_at"].isoformat() if isinstance(t.get("created_at"), datetime) else str(t.get("created_at", ""))
        })

    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return templates.TemplateResponse("admin/client_transfers.html", {
        "request": request,
        "active_view": "admin-client-transfers",
        "title": "Client Transfers",
        "user": {"firstName": "Admin", "lastName": "User"},
        "transfers": transfer_list,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "services": {},
        "service_details": {}
    })


@router.get("/admin/admin-transfers", response_class=HTMLResponse)
async def admin_admin_transfers_page(request: Request):
    """Serve the admin transfers management page."""
    from database import db
    from datetime import datetime, timezone

    page = int(request.query_params.get("page", 1))
    limit = 20

    query = {"source": "admin"}
    skip = (page - 1) * limit
    total = await db.db.wire_transfers.count_documents(query)
    transfers = await db.db.wire_transfers.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)

    transfer_list = []
    for t in transfers:
        user = await db.db.users.find_one({"_id": ObjectId(t["user_id"])}) if t.get("user_id") else None
        transfer_list.append({
            "id": str(t.get("_id", "")),
            "transfer_id": t.get("transfer_id", ""),
            "type": t.get("type", ""),
            "from_account_id": t.get("from_account_id", ""),
            "to_account_id": t.get("to_account_id", ""),
            "amount": t.get("amount", 0),
            "description": t.get("description", ""),
            "status": t.get("status", ""),
            "user_name": f"{user['first_name']} {user['last_name']}" if user else "Unknown",
            "user_email": user["email"] if user else "Unknown",
            "created_at": t["created_at"].isoformat() if isinstance(t.get("created_at"), datetime) else str(t.get("created_at", ""))
        })

    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return templates.TemplateResponse("admin/admin_transfers.html", {
        "request": request,
        "active_view": "admin-admin-transfers",
        "title": "Admin Transfers",
        "user": {"firstName": "Admin", "lastName": "User"},
        "transfers": transfer_list,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "services": {},
        "service_details": {}
    })


# ==================== Modify Balance Route ====================

@router.get("/admin/modify-balance", response_class=HTMLResponse)
async def admin_modify_balance_page(request: Request):
    """Serve the modify balance page."""
    return templates.TemplateResponse("admin/modify_balance.html", {
        "request": request,
        "active_view": "admin-modify-balance",
        "title": "Modify Balance",
        "user": {"firstName": "Admin", "lastName": "User"},
        "services": {},
        "service_details": {}
    })


# ==================== Notifications Route ====================

@router.get("/admin/notifications", response_class=HTMLResponse)
async def admin_notifications_page(request: Request):
    """Serve the notifications management page."""
    from database import db
    from datetime import datetime, timezone

    page = int(request.query_params.get("page", 1))
    limit = 20

    skip = (page - 1) * limit
    total = await db.db.notifications.count_documents({})
    notifications = await db.db.notifications.find({}).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)

    notification_list = []
    for n in notifications:
        recipient_name = "All Users"
        recipient_email = ""
        if n.get("recipient_id"):
            try:
                user = await db.db.users.find_one({"_id": ObjectId(n["recipient_id"])})
                if user:
                    recipient_name = f"{user['first_name']} {user['last_name']}"
                    recipient_email = user["email"]
            except Exception:
                pass

        notification_list.append({
            "id": str(n.get("_id", "")),
            "title": n.get("title", ""),
            "message": n.get("message", ""),
            "type": n.get("type", "info"),
            "is_broadcast": n.get("is_broadcast", False),
            "recipient_name": recipient_name,
            "recipient_email": recipient_email,
            "read": n.get("read", False),
            "created_at": n["created_at"].isoformat() if isinstance(n.get("created_at"), datetime) else str(n.get("created_at", ""))
        })

    # Get all users for recipient dropdown
    all_users = await db.db.users.find({"is_active": True}).to_list(length=10000)
    user_list = [{"id": str(u["_id"]), "name": f"{u['first_name']} {u['last_name']}", "email": u["email"]} for u in all_users]

    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return templates.TemplateResponse("admin/notifications.html", {
        "request": request,
        "active_view": "admin-notifications",
        "title": "Notifications",
        "user": {"firstName": "Admin", "lastName": "User"},
        "notifications": notification_list,
        "users": user_list,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "services": {},
        "service_details": {}
    })