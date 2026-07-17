#!/usr/bin/env python3
"""
Seed script for Radisson Bank database.
Creates admin user, test users, enrolled accounts, and sample transactions.
Run: python seed_database.py
"""
import pymongo
import bcrypt
import secrets
from datetime import datetime, timedelta, timezone
from bson import ObjectId

ATLAS_URI = "mongodb+srv://brockbailey706_db_user:VAjJy8CSr9N9wYBi@cluster0.mzeaxhl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

client = pymongo.MongoClient(ATLAS_URI)
db = client["radisson_bank"]

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def generate_account_number(prefix: str = "RAD") -> str:
    return prefix + ''.join([str(secrets.randbelow(10)) for _ in range(8)])

now = datetime.now(timezone.utc)

print("Connected to MongoDB Atlas")
print(f"Database: radisson_bank")
print()

# ==================== Clear existing data ====================
collections = ["users", "enrolled_accounts", "transactions", "wire_transfers", "notifications", "sessions", "pending_applications"]
for col in collections:
    result = db[col].drop()
    print(f"Dropped collection: {col}")

# ==================== Create Admin User ====================
admin_id = ObjectId()
admin_doc = {
    "_id": admin_id,
    "email": "admin@radissonbank.com",
    "password_hash": hash_password("admin123"),
    "first_name": "Admin",
    "last_name": "User",
    "phone": "555-0100",
    "role": "admin",
    "created_at": now,
    "updated_at": now,
    "preferences": {"language": "en", "notifications": {"email": True, "sms": True}},
    "addresses": [],
    "is_active": True
}
db.users.insert_one(admin_doc)
print(f"Created admin user: admin@radissonbank.com / admin123")

# ==================== Create Test Users ====================
users_data = [
    {
        "email": "john.doe@email.com",
        "password": "password123",
        "first_name": "John",
        "last_name": "Doe",
        "phone": "555-0101",
    },
    {
        "email": "jane.smith@email.com",
        "password": "password123",
        "first_name": "Jane",
        "last_name": "Smith",
        "phone": "555-0102",
    },
    {
        "email": "bob.wilson@email.com",
        "password": "password123",
        "first_name": "Bob",
        "last_name": "Wilson",
        "phone": "555-0103",
    },
    {
        "email": "alice.johnson@email.com",
        "password": "password123",
        "first_name": "Alice",
        "last_name": "Johnson",
        "phone": "555-0104",
    },
    {
        "email": "charlie.brown@email.com",
        "password": "password123",
        "first_name": "Charlie",
        "last_name": "Brown",
        "phone": "555-0105",
    },
]

user_ids = []
for u in users_data:
    uid = ObjectId()
    user_ids.append(str(uid))
    doc = {
        "_id": uid,
        "email": u["email"],
        "password_hash": hash_password(u["password"]),
        "first_name": u["first_name"],
        "last_name": u["last_name"],
        "phone": u["phone"],
        "role": "user",
        "created_at": now - timedelta(days=30),
        "updated_at": now,
        "preferences": {"language": "en", "notifications": {"email": True, "sms": True}},
        "addresses": [],
        "is_active": True
    }
    db.users.insert_one(doc)
    print(f"Created user: {u['email']} / {u['password']}")

# ==================== Create Enrolled Accounts ====================
accounts_data = [
    # John Doe - Checking + Savings
    {
        "user_id": user_ids[0],
        "suite_id": "radisson-one",
        "account_type": "checking",
        "product_name": "Radisson One Checking",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 5250.75,
        "features": {"overdraft_protection": True, "debit_card": True}
    },
    {
        "user_id": user_ids[0],
        "suite_id": "radisson-one",
        "account_type": "savings",
        "product_name": "Radisson One Savings",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 12800.00,
        "features": {"apy": 0.01}
    },
    # Jane Smith - Checking + Credit Card
    {
        "user_id": user_ids[1],
        "suite_id": "radisson-one",
        "account_type": "checking",
        "product_name": "Radisson One Checking",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 3420.50,
        "features": {"overdraft_protection": False, "debit_card": True}
    },
    {
        "user_id": user_ids[1],
        "suite_id": "radisson-one",
        "account_type": "credit-card",
        "product_name": "Radisson Enjoy Cash",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 1250.00,
        "credit_limit": 10000.00,
        "apr": 19.99,
        "features": {}
    },
    # Bob Wilson - Premier Checking + Savings + Credit Card
    {
        "user_id": user_ids[2],
        "suite_id": "radisson-premier",
        "account_type": "checking",
        "product_name": "Radisson Premier Checking",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 28500.00,
        "features": {"overdraft_protection": True, "debit_card": True}
    },
    {
        "user_id": user_ids[2],
        "suite_id": "radisson-premier",
        "account_type": "savings",
        "product_name": "Radisson Premier Savings",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 45000.00,
        "features": {"apy": 0.15}
    },
    {
        "user_id": user_ids[2],
        "suite_id": "radisson-premier",
        "account_type": "credit-card",
        "product_name": "Radisson Enjoy Travel",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 750.00,
        "credit_limit": 25000.00,
        "apr": 15.99,
        "features": {}
    },
    # Alice Johnson - Confidence Checking
    {
        "user_id": user_ids[3],
        "suite_id": "radisson-confidence",
        "account_type": "checking",
        "product_name": "Radisson Confidence Checking",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 890.25,
        "features": {"overdraft_protection": False, "debit_card": True}
    },
    # Charlie Brown - Checking + Savings + Loan
    {
        "user_id": user_ids[4],
        "suite_id": "radisson-one",
        "account_type": "checking",
        "product_name": "Radisson One Checking",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 1575.00,
        "features": {"overdraft_protection": True, "debit_card": True}
    },
    {
        "user_id": user_ids[4],
        "suite_id": "radisson-one",
        "account_type": "savings",
        "product_name": "Radisson One Savings",
        "account_number": generate_account_number(),
        "status": "active",
        "balance": 7500.00,
        "features": {"apy": 0.01}
    },
]

account_ids = []
for a in accounts_data:
    aid = ObjectId()
    account_ids.append({"id": str(aid), "user_id": a["user_id"], "account_number": a["account_number"]})
    doc = {
        "_id": aid,
        "user_id": a["user_id"],
        "suite_id": a["suite_id"],
        "account_type": a["account_type"],
        "product_name": a["product_name"],
        "account_number": a["account_number"],
        "status": a["status"],
        "balance": a["balance"],
        "opened_date": now - timedelta(days=60),
        "features": a.get("features", {}),
        "credit_limit": a.get("credit_limit"),
        "apr": a.get("apr"),
        "original_amount": a.get("original_amount"),
        "monthly_payment": a.get("monthly_payment"),
        "term_months": a.get("term_months"),
    }
    db.enrolled_accounts.insert_one(doc)
    print(f"Created account: {a['product_name']} ({a['account_number']}) - ${a['balance']:,.2f}")

# ==================== Create Sample Transactions ====================
import random

merchants = {
    "shopping": ["Amazon", "Target", "Walmart", "Best Buy", "eBay"],
    "groceries": ["Kroger", "Whole Foods", "Safeway", "Publix", "Costco"],
    "entertainment": ["Netflix", "Spotify", "AMC Theaters", "Disney+"],
    "dining": ["Chipotle", "McDonald's", "Starbucks", "Olive Garden", "Subway"],
    "travel": ["Uber", "Delta Airlines", "Marriott", "Airbnb"],
    "bills": ["Electric Company", "Water Utility", "Internet Provider", "Phone Bill"],
    "income": ["Employer Payroll", "Direct Deposit"],
}

categories = ["shopping", "groceries", "entertainment", "dining", "travel", "bills", "income"]
transactions = []

for acc in account_ids:
    # Generate 30-60 transactions per account over the last 90 days
    num_tx = random.randint(30, 60)
    for _ in range(num_tx):
        category = random.choice(categories)
        if category == "income":
            amount = round(random.uniform(800, 5000), 2)
            description = random.choice(merchants["income"])
        else:
            amount = -round(random.uniform(5, 300), 2)
            description = f"Purchase at {random.choice(merchants.get(category, merchants['shopping']))}"

        days_ago = random.randint(0, 90)
        tx_date = now - timedelta(days=days_ago, hours=random.randint(8, 20), minutes=random.randint(0, 59))

        tx = {
            "id": str(ObjectId()),
            "user_id": acc["user_id"],
            "account_id": acc["account_number"],
            "date": tx_date,
            "description": description,
            "amount": amount,
            "category": category,
            "merchant_name": description.replace("Purchase at ", "") if category != "income" else None,
            "created_at": now
        }
        transactions.append(tx)

if transactions:
    db.transactions.insert_many(transactions)
    print(f"Created {len(transactions)} sample transactions")

# ==================== Create Sample Wire Transfers ====================
wire_transfers = []

# Admin-initiated transfers
admin_transfers_data = [
    {"type": "credit", "amount": 5000.00, "desc": "Initial account funding", "to_idx": 0},
    {"type": "credit", "amount": 2500.00, "desc": "Promotional bonus", "to_idx": 2},
    {"type": "debit", "amount": 1000.00, "desc": "Wire transfer out", "to_idx": 4},
    {"type": "credit", "amount": 10000.00, "desc": "Business deposit", "to_idx": 4},
]

for at in admin_transfers_data:
    tid = ObjectId()
    acc = account_ids[at["to_idx"]]
    wt = {
        "_id": tid,
        "transfer_id": "TXF-" + secrets.token_hex(8).upper(),
        "type": at["type"],
        "source": "admin",
        "from_account_id": "ADMIN-TREASURY",
        "to_account_id": acc["account_number"],
        "amount": at["amount"],
        "description": at["desc"],
        "admin_id": str(admin_id),
        "user_id": acc["user_id"],
        "status": "completed",
        "created_at": now - timedelta(days=random.randint(1, 30)),
        "updated_at": now
    }
    wire_transfers.append(wt)

# Client-initiated transfers (simulated)
client_transfers_data = [
    {"amount": 500.00, "desc": "Transfer to savings"},
    {"amount": 200.00, "desc": "Monthly bill payment"},
    {"amount": 1500.00, "desc": "Rent payment"},
]

for ct in client_transfers_data:
    tid = ObjectId()
    acc = account_ids[0]
    wt = {
        "_id": tid,
        "transfer_id": "TXF-" + secrets.token_hex(8).upper(),
        "type": "debit",
        "source": "client",
        "from_account_id": acc["account_number"],
        "to_account_id": "EXTERNAL",
        "amount": ct["amount"],
        "description": ct["desc"],
        "admin_id": "",
        "user_id": acc["user_id"],
        "status": "completed",
        "created_at": now - timedelta(days=random.randint(1, 14)),
        "updated_at": now
    }
    wire_transfers.append(wt)

if wire_transfers:
    db.wire_transfers.insert_many(wire_transfers)
    print(f"Created {len(wire_transfers)} wire transfers")

# ==================== Create Sample Notifications ====================
notifications_data = [
    {"title": "Welcome to Radisson Bank", "message": "Thank you for opening an account with us!", "type": "info", "broadcast": True},
    {"title": "System Maintenance", "message": "Scheduled maintenance on Saturday 2AM-4AM EST.", "type": "warning", "broadcast": True},
    {"title": "New Feature: Mobile Deposits", "message": "You can now deposit checks using our mobile app.", "type": "info", "broadcast": True},
]

notifications = []
for n in notifications_data:
    if n["broadcast"]:
        active_users = list(db.users.find({"is_active": True, "role": "user"}))
        for user in active_users:
            doc = {
                "title": n["title"],
                "message": n["message"],
                "type": n["type"],
                "recipient_id": str(user["_id"]),
                "is_broadcast": True,
                "admin_id": str(admin_id),
                "read": False,
                "created_at": now - timedelta(days=random.randint(1, 7))
            }
            notifications.append(doc)
    else:
        doc = {
            "title": n["title"],
            "message": n["message"],
            "type": n["type"],
            "recipient_id": None,
            "is_broadcast": True,
            "admin_id": str(admin_id),
            "read": False,
            "created_at": now - timedelta(days=random.randint(1, 7))
        }
        notifications.append(doc)

if notifications:
    db.notifications.insert_many(notifications)
    print(f"Created {len(notifications)} notifications")

# ==================== Summary ====================
print()
print("=" * 50)
print("SEED COMPLETE")
print("=" * 50)
print(f"Database: radisson_bank (MongoDB Atlas)")
print(f"Collections: {', '.join(collections)}")
print()
print("Users created:")
for u in users_data:
    print(f"  {u['email']} / {u['password']}")
print(f"  admin@radissonbank.com / admin123")
print()
print(f"Accounts: {len(accounts_data)}")
print(f"Transactions: {len(transactions)}")
print(f"Wire Transfers: {len(wire_transfers)}")
print(f"Notifications: {len(notifications)}")
