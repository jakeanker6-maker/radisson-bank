from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

router = APIRouter()

# Initialize templates
templates = Jinja2Templates(directory="templates")

# Load mock user data (embedded for now)
def get_mock_user_data():
    return {
        "user": {
            "firstName": "John",
            "lastName": "Doe",
            "email": "john.doe@email.com",
            "memberId": "RAD-45832",
            "memberSince": "March 2019"
        },
        "accounts": [
            {
                "id": "checking-1",
                "type": "Radisson One Checking",
                "balance": 4250.00,
                "availableBalance": 4100.00,
                "accountNumber": "****4532",
                "status": "active"
            },
            {
                "id": "savings-1",
                "type": "Radisson One Savings",
                "balance": 12800.00,
                "availableBalance": 12800.00,
                "accountNumber": "****8821",
                "status": "active"
            },
            {
                "id": "credit-1",
                "type": "Radisson Enjoy Cash",
                "balance": 1850.00,
                "creditLimit": 10000.00,
                "accountNumber": "****7621",
                "status": "active",
                "paymentDueDate": "May 15, 2024",
                "minimumPayment": 75.00
            }
        ],
        "transactions": [
            {"id": "t1", "date": "2024-04-14", "description": "Payroll Deposit", "amount": 2850.00, "category": "income", "accountId": "checking-1"},
            {"id": "t2", "date": "2024-04-13", "description": "Amazon.com", "amount": -67.99, "category": "shopping", "accountId": "checking-1"},
            {"id": "t3", "date": "2024-04-12", "description": "Transfer to Savings", "amount": -500.00, "category": "transfer", "accountId": "checking-1"},
            {"id": "t4", "date": "2024-04-11", "description": "Netflix", "amount": -15.99, "category": "entertainment", "accountId": "checking-1"},
            {"id": "t5", "date": "2024-04-10", "description": "Grocery Store", "amount": -124.56, "category": "groceries", "accountId": "checking-1"}
        ],
        "alerts": [
            {"id": "a1", "type": "info", "title": "New Statement Available", "message": "Your April 2024 statement is ready to view", "date": "2024-04-14"},
            {"id": "a2", "type": "offer", "title": "Special Rate Offer", "message": "You may qualify for a lower rate on your mortgage", "date": "2024-04-12"}
        ],
        "services": {
            "personal": [
                {"name": "Checking Accounts", "icon": "wallet", "link": "/checking", "submenu": [
                    {"name": "Radisson One Checking", "link": "/checking/truist-one-banking"},
                    {"name": "Radisson Confidence", "link": "/checking/confidence-banking"},
                    {"name": "Premier Banking", "link": "/checking/premier-banking"}
                ]},
                {"name": "Savings & CDs", "icon": "piggy-bank", "link": "/savings", "submenu": [
                    {"name": "Radisson One Savings", "link": "/savings"},
                    {"name": "Money Market", "link": "/savings/money-market"},
                    {"name": "Certificates of Deposit", "link": "/savings/certificates-of-deposit"}
                ]},
                {"name": "Credit Cards", "icon": "credit-card", "link": "/credit-cards", "submenu": [
                    {"name": "Enjoy Cash", "link": "/credit-cards/enjoy-cash"},
                    {"name": "Enjoy Travel", "link": "/credit-cards/enjoy-travel"},
                    {"name": "Secured Card", "link": "/credit-cards/secured"}
                ]},
                {"name": "Mortgages", "icon": "home", "link": "/mortgage", "submenu": [
                    {"name": "Buy a Home", "link": "/mortgage/buy-home"},
                    {"name": "Refinance", "link": "/mortgage/refinance"},
                    {"name": "First-Time Buyer", "link": "/mortgage/first-time-homebuyer"}
                ]},
                {"name": "Loans", "icon": "file-document", "link": "/loans", "submenu": [
                    {"name": "Personal Loans", "link": "/loans/personal"},
                    {"name": "Auto Loans", "link": "/loans/auto"},
                    {"name": "Home Equity", "link": "/loans/home-equity"}
                ]}
            ],
            "business": [
                {"name": "Business Checking", "icon": "briefcase", "link": "/small-business/checking", "submenu": []},
                {"name": "Business Loans", "icon": "building", "link": "/small-business/loans", "submenu": []},
                {"name": "Merchant Services", "icon": "terminal", "link": "/small-business/merchant-services", "submenu": []}
            ],
            
            "support": [
                {"name": "Message Center", "icon": "message-circle", "link": "/support/message-center", "submenu": []},
                {"name": "Find a Branch", "icon": "map-pin", "link": "/locations", "submenu": []},
                {"name": "Contact Us", "icon": "phone", "link": "/contact-us", "submenu": []}
            ],
            "bills": [
                {"name": "Utilities", "icon": "zap", "link": "#", "submenu": [
                    {"name": "Electricity", "link": "#"},
                    {"name": "Gas/Heating", "link": "#"},
                    {"name": "Water/Sewer", "link": "#"}
                ]},
                {"name": "Telecom", "icon": "phone", "link": "#", "submenu": [
                    {"name": "Mobile Phone", "link": "#"},
                    {"name": "Landline", "link": "#"},
                    {"name": "Internet", "link": "#"}
                ]},
                {"name": "Media & Entertainment", "icon": "tv", "link": "#", "submenu": [
                    {"name": "Cable/Satellite", "link": "#"},
                    {"name": "Streaming Services", "link": "#"},
                    {"name": "Netflix", "link": "#"},
                    {"name": "Spotify", "link": "#"}
                ]},
                {"name": "Insurance", "icon": "shield", "link": "#", "submenu": [
                    {"name": "Health Insurance", "link": "#"},
                    {"name": "Auto Insurance", "link": "#"},
                    {"name": "Home Insurance", "link": "#"},
                    {"name": "Life Insurance", "link": "#"}
                ]},
                {"name": "Housing", "icon": "home", "link": "#", "submenu": [
                    {"name": "Rent", "link": "#"},
                    {"name": "Mortgage", "link": "#"},
                    {"name": "HOA Fees", "link": "#"},
                    {"name": "Trash/Waste", "link": "#"}
                ]},
                {"name": "Other Bills", "icon": "file-text", "link": "#", "submenu": [
                    {"name": "Child Support", "link": "#"},
                    {"name": "Alimony", "link": "#"},
                    {"name": "Union Dues", "link": "#"}
                ]}
            ],
            "lifestyle": [
                {"name": "Sports Betting", "icon": "trophy", "link": "#", "submenu": [
                    {"name": "NFL Betting", "link": "#"},
                    {"name": "NBA Betting", "link": "#"},
                    {"name": "MLB Betting", "link": "#"},
                    {"name": "MLB Betting", "link": "#"},
                    {"name": "NHL Betting", "link": "#"},
                    {"name": "College Sports", "link": "#"},
                    {"name": "Horse Racing", "link": "#"}
                ]},
                {"name": "Prediction Markets", "icon": "TrendingUp", "link": "#", "submenu": [
                    {"name": "Election Bets", "link": "#"},
                    {"name": "Policy Markets", "link": "#"},
                    {"name": "Event Outcomes", "link": "#"},
                    {"name": "Economics", "link": "#"}
                ]},
                {"name": "Cryptocurrency", "icon": "bitcoin", "link": "#", "submenu": [
                    {"name": "Bitcoin", "link": "#"},
                    {"name": "Ethereum", "link": "#"},
                    {"name": "Solana", "link": "#"},
                    {"name": "Crypto Exchanges", "link": "#"},
                    {"name": "NFTs", "link": "#"},
                    {"name": "DeFi", "link": "#"}
                ]},
                {"name": "Stock Trading", "icon": "line-chart", "link": "#", "submenu": [
                    {"name": "Brokerages", "link": "#"},
                    {"name": "Robinhood", "link": "#"},
                    {"name": "Fidelity", "link": "#"},
                    {"name": "Schwab", "link": "#"},
                    {"name": "Webull", "link": "#"},
                    {"name": "Day Trading", "link": "#"}
                ]},
                {"name": "P2P Payments", "icon": "users", "link": "#", "submenu": [
                    {"name": "Venmo", "link": "#"},
                    {"name": "Zelle", "link": "#"},
                    {"name": "PayPal", "link": "#"},
                    {"name": "Cash App", "link": "#"}
                ]},
                {"name": "Gaming & Entertainment", "icon": "gamepad", "link": "#", "submenu": [
                    {"name": "Xbox", "link": "#"},
                    {"name": "PlayStation", "link": "#"},
                    {"name": "Steam", "link": "#"},
                    {"name": "Google Play", "link": "#"},
                    {"name": "App Store", "link": "#"},
                    {"name": "Twitch", "link": "#"}
                ]}
            ]
        },
        "service_details": {
            "checking": {
                "title": "Checking Accounts",
                "description": "Manage your everyday banking with our flexible checking accounts. Enjoy no overdraft fees, free ATM access, and easy mobile deposits.",
                "products": [
                    {"name": "Radisson One Checking", "fee": "$12/month", "feeWaiver": "Direct deposit $500+", "features": ["No overdraft fees", "Free ATM access", "Mobile deposit"]},
                    {"name": "Radisson Confidence", "fee": "$0", "feeWaiver": "N/A", "features": ["No overdraft possible", "For rebuilding credit"]},
                    {"name": "Premier Banking", "fee": "$25/month", "feeWaiver": "Maintain $5,000 balance", "features": ["Dedicated banker", "Premium rewards"]}
                ],
                "applyUrl": "/checking/apply"
            },
"savings": {
        "title": "Savings Accounts",
        "description": "Grow your money with competitive rates on savings accounts and certificates of deposit.",
                "products": [
                    {"name": "Radisson One Savings", "apy": "0.01%", "minBalance": "$50", "features": ["No monthly fee", "Linked to checking"]},
                    {"name": "Money Market", "apy": "0.15%", "minBalance": "$2,500", "features": ["Higher yields", "Check writing"]},
                    {"name": "CD 12 Month", "apy": "0.35%", "minBalance": "$500", "features": ["Fixed rate", "FDIC insured"]}
                ],
                "applyUrl": "/savings/apply"
            },
            "credit-cards": {
                "title": "Credit Cards",
                "description": "Choose from our selection of rewards credit cards with cash back, travel points, and low APR options.",
                "products": [
                    {"name": "Enjoy Cash", "apr": "14.99%-24.99%", "annualFee": "$0", "rewards": "2% cash back on dining, gas", "creditNeeded": "Good-Excellent"},
                    {"name": "Enjoy Travel", "apr": "15.99%-24.99%", "annualFee": "$95", "rewards": "3x points on travel", "creditNeeded": "Good-Excellent"},
                    {"name": "Enjoy Beyond", "apr": "9.99%-18.99%", "annualFee": "$0", "rewards": "1% cash back", "creditNeeded": "Good-Excellent"},
                    {"name": "Secured", "apr": "24.99%", "annualFee": "$0", "rewards": "1% cash back", "creditNeeded": "No credit needed"}
                ],
                "applyUrl": "/credit-cards/apply",
                "disclosures": ["APR will vary based on creditworthiness.", "Promotional APR offers subject to credit approval."]
            },
            "mortgage": {
                "title": "Mortgages",
                "description": "Finance your dream home with competitive rates and flexible options for first-time buyers and refinancing.",
                "products": [
                    {"name": "Purchase", "rate": "6.875%", "apr": "7.012%", "downPayment": "3%", "types": ["Conventional", "FHA 3.5%", "VA 0%", "USDA 0%"]},
                    {"name": "Refinance", "rate": "6.75%", "apr": "6.875%", "downPayment": "0%", "types": ["Rate/term", "Cash out", "FHA streamline"]},
                    {"name": "Doctor Loan", "rate": "6.625%", "apr": "6.75%", "downPayment": "0%", "types": ["For medical professionals"]}
                ],
                "applyUrl": "/mortgage/apply",
                "disclosures": ["Rates subject to change. APR includes origination fees.", "HMDA: Equal opportunity lender."]
            },
"loans": {
        "title": "Personal Loans",
        "description": "Get funding for home improvements, debt consolidation, vehicles, or unexpected expenses.",
                "products": [
                    {"name": "Personal Loan", "apr": "6.99%-18.99%", "amount": "$2,000-$50,000", "term": "12-60 months"},
                    {"name": "Auto Loan (New)", "apr": "4.99%-9.99%", "amount": "$7,500-$100,000", "term": "36-84 months"},
                    {"name": "Auto Loan (Used)", "apr": "5.99%-10.99%", "amount": "$7,500-$100,000", "term": "36-72 months"},
                    {"name": "HELOC", "apr": "7.50%", "amount": "$10,000-$250,000", "term": "Revolving"}
                ],
                "applyUrl": "/loans/apply",
                "disclosures": ["APR varies by credit score. Truth in Lending disclosure required."]
            },
            "small-business": {
                "title": "Business Banking",
                "description": "Solutions for small to medium businesses including checking, loans, and payment processing.",
                "products": [
                    {"name": "Business Checking", "fee": "$15/month", "features": ["150 transactions free", "Cash deposit $5,000"]},
                    {"name": "Business Loan", "apr": "7.5%-12%", "amount": "$10,000-$2M", "features": ["Working capital", "Equipment"]},
                    {"name": "Merchant Services", "fee": "2.75% + $0.10", "features": ["Card processing", "POS systems"]}
                ],
                "applyUrl": "/small-business/apply"
            },
            "bills": {
                "title": "Pay Bills",
                "description": "Pay your regular bills including utilities, phone, internet, insurance, and more.",
                "products": [
                    {"name": "Electricity", "link": "#"},
                    {"name": "Gas/Heating", "link": "#"},
                    {"name": "Water/Sewer", "link": "#"},
                    {"name": "Mobile Phone", "link": "#"},
                    {"name": "Landline", "link": "#"},
                    {"name": "Internet", "link": "#"},
                    {"name": "Cable/Satellite", "link": "#"},
                    {"name": "Streaming Services", "link": "#"},
                    {"name": "Health Insurance", "link": "#"},
                    {"name": "Auto Insurance", "link": "#"},
                    {"name": "Home Insurance", "link": "#"},
                    {"name": "Rent", "link": "#"},
                    {"name": "Mortgage", "link": "#"},
                    {"name": "HOA Fees", "link": "#"}
                ]
            },
            "lifestyle": {
                "title": "Lifestyle & Finance",
                "description": "Access sports betting, prediction markets, crypto, stock trading, and more.",
                "products": [
                    {"name": "Sports Betting", "link": "#"},
                    {"name": "Prediction Markets", "link": "#"},
                    {"name": "Cryptocurrency", "link": "#"},
                    {"name": "Stock Trading", "link": "#"},
                    {"name": "P2P Payments", "link": "#"},
                    {"name": "Gaming & Entertainment", "link": "#"}
                ]
            }
        },
        "regulatory": {
            "equalHousing": True,
            "fdicMember": True,
            "nmlsNumber": "123456",
            "fairLending": "We don't discriminate. Equal Housing Lender."
        },
        "enrolled_services": {
            "checking": [{
                "id": "svc_chk_001",
                "type": "Radisson One Checking",
                "account_number": "****4532",
                "status": "active",
                "opened_date": "2024-01-15",
                "balance": 4250.00,
                "features": {"overdraft_protection": False, "debit_card": True}
            }],
            "savings": [{
                "id": "svc_sav_001",
                "type": "Radisson One Savings",
                "account_number": "****8821",
                "status": "active",
                "opened_date": "2024-01-15",
                "balance": 12800.00,
                "apy": 0.01
            }],
            "credit_cards": [{
                "id": "svc_cc_001",
                "type": "Enjoy Cash",
                "card_number": "****7621",
                "status": "active",
                "opened_date": "2024-02-01",
                "balance": 1850.00,
                "credit_limit": 10000.00,
                "apr": 19.99
            }],
            "loans": [],
            "mortgages": [],
            "heloc": [],
            "digital_banking": {
                "online_banking": {"enabled": True, "enrolled_date": "2024-01-15"},
                "mobile_app": {"enabled": False}
            }
        },
        "pending_applications": []
    }

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Redirect to dashboard home."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard/home", status_code=301)