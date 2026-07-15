# User Dashboard Design Spec

## Overview

Redesign the Radisson Bank user dashboard with a restructured sidebar navigation containing grouped tabs: Dashboard Overview, Transfers (domestic + foreign), Loans (request + track), Credit Cards, Payments (bills, Zelle, CashApp), Lifestyle, and Support. All pages are fully functional with backend integration.

## Sidebar Navigation Structure

```
Overview                    → /dashboard/home
My Accounts                 → /my-accounts
Transactions                → /dashboard/transactions

▼ Transfers
    Domestic Transfer       → /dashboard/transfers/domestic
    Foreign Transfer        → /dashboard/transfers/foreign

▼ Loans
    Request Loan            → /dashboard/loans/request
    Track Loans             → /dashboard/loans/track

Credit Cards                → /dashboard/credit-cards

▼ Payments
    Pay Bills               → /dashboard/payments/bills
    Zelle                   → /dashboard/payments/zelle
    CashApp                 → /dashboard/payments/cashapp

Lifestyle                   → /dashboard/lifestyle
Support                     → /dashboard/support
```

Collapsible groups (Transfers, Loans, Payments) expand/collapse with a rotating chevron icon. Existing items remain as single links.

## Architecture

Fully modular approach — each sidebar item is its own route/template. Each page handles its own data fetching from the backend API. All pages extend `dashboard_base.html` and use the existing `-truist` CSS class prefix.

## Pages

### 1. Transfers — Domestic Transfer (`/dashboard/transfers/domestic`)

**Form fields:**
- From account (dropdown of user's checking/savings accounts)
- To account: external bank account
  - Routing number (9 digits)
  - Account number
  - Account holder name
- Amount (positive number)
- Description/Memo (optional text)
- Transfer date (default: now, option to schedule)

**Features:**
- Saved external accounts list for repeat transfers
- Transfer history (recent domestic transfers, paginated)
- Confirmation modal before submission
- Success/failure status display

**Backend API:**
- `POST /api/transfers/domestic` — creates transfer record, validates routing number, deducts from source account
- `GET /api/transfers/domestic/history` — list user's domestic transfer history

**Request model:**
```json
{
  "from_account_id": "string",
  "to_routing_number": "string (9 digits)",
  "to_account_number": "string",
  "to_holder_name": "string",
  "amount": "number > 0",
  "description": "string (optional)",
  "transfer_date": "datetime (optional, default now)"
}
```

### 2. Transfers — Foreign Transfer (`/dashboard/transfers/foreign`)

**Form fields:**
- From account (dropdown of user's checking/savings accounts)
- Recipient name (full legal name)
- Recipient bank name
- Recipient bank SWIFT/BIC code (8 or 11 characters)
- Recipient IBAN (up to 34 characters, alphanumeric)
- Recipient address (street, city, country, postal code)
- Amount (positive number)
- Currency (USD default, with common options: EUR, GBP, CAD, MXN, JPY)
- Purpose of transfer (dropdown: family support, education, business, investment, property, other)
- Reference/Message (optional text)

**Features:**
- Fee display (flat fee for international wires, e.g. $35, displayed prominently)
- Exchange rate display (informational)
- Confirmation modal with full details including total debit (amount + fee)
- Transfer history (recent foreign transfers, paginated)

**Backend API:**
- `POST /api/transfers/foreign` — creates transfer record with additional fields (SWIFT, IBAN, currency, fees), deducts from source account + fee
- `GET /api/transfers/foreign/history` — list user's foreign transfer history

**Request model:**
```json
{
  "from_account_id": "string",
  "recipient_name": "string",
  "recipient_bank_name": "string",
  "swift_code": "string (8-11 chars)",
  "iban": "string (up to 34 chars)",
  "recipient_address": {
    "street": "string",
    "city": "string",
    "country": "string",
    "postal_code": "string"
  },
  "amount": "number > 0",
  "currency": "string (default USD)",
  "purpose": "string",
  "description": "string (optional)"
}
```

### 3. Loans — Request Loan (`/dashboard/loans/request`)

**Page layout:**
- Grid of loan product cards: Personal Loan, Auto Loan, Mortgage, HELOC
- Each card shows: product name, APR range, amount range, term range, brief description

**Modal form (multi-step):**

Personal Loan steps:
1. Purpose (debt consolidation, home improvement, major purchase, other)
2. Amount & Term (amount slider/input, term selection)
3. Employment information (employer name, annual income, employment status)
4. Review & Submit (summary of all inputs, confirm)

Auto Loan steps:
1. Vehicle type (new/used)
2. Vehicle value & Down payment
3. Term selection
4. Review & Submit

Mortgage steps:
1. Property type (purchase, refinance, cash-out refinance)
2. Loan amount & Property value
3. Down payment percentage
4. Review & Submit

HELOC steps:
1. Property value
2. Existing mortgage? (yes/no, current balance if yes)
3. Credit limit requested
4. Review & Submit

**On submit:** calls existing `POST /api/enroll/{loan-type}` endpoints
**Success:** shows confirmation with application ID and next steps

### 4. Loans — Track Loans (`/dashboard/loans/track`)

**Active loans section:**
- Cards for each enrolled loan showing:
  - Loan type and product name
  - Original loan amount
  - Current balance
  - Monthly payment amount
  - APR
  - Term (months remaining)
  - Progress bar (original vs current balance, percentage paid off)
  - Next payment date and amount due

**Pending applications section:**
- List of submitted loan applications with:
  - Application ID
  - Loan type
  - Submitted date
  - Status badge (pending_review, approved, rejected, in_progress)
- Click to expand: steps completed, status history, details

**Backend:** Uses existing `GET /api/services/my-services` for enrolled loans, `GET /api/enroll/applications` for pending apps

### 5. Credit Cards (`/dashboard/credit-cards`)

**Top section — Enrolled Cards:**
- Card grid showing each enrolled credit card as a visual card component
- Each card shows:
  - Card type name (e.g., "Radisson Enjoy Cash")
  - Last 4 digits
  - Current balance
  - Credit limit
  - Available credit (limit - balance)
  - Payment due date
  - Minimum payment due
- Credit utilization bar (balance/limit ratio, color-coded: green <30%, yellow 30-70%, red >70%)
- "Make a Payment" button → links to internal transfer from checking to card

**Bottom section — Product Catalog:**
- Grid of available credit card products:
  - Enjoy Cash: 2% cash back on dining/gas, $0 annual fee, APR 14.99%-24.99%
  - Enjoy Travel: 3x points on travel, $95 annual fee, APR 15.99%-24.99%
  - Enjoy Beyond: 1% cash back, $0 annual fee, APR 9.99%-18.99%
  - Secured: For building credit, $0 annual fee, APR 24.99%
- Each product card shows: name, APR range, annual fee, rewards, credit needed
- "Apply" button opens enrollment modal
- On submit: calls `POST /api/enroll/credit-card`

**Backend:** Uses existing `GET /api/services/my-services` for enrolled cards, existing `service_details["credit-cards"]` for catalog data

### 6. Payments — Pay Bills (`/dashboard/payments/bills`)

**Category-based interface:**
- Utilities (Electricity, Gas/Heating, Water/Sewer)
- Telecom (Mobile Phone, Landline, Internet)
- Media & Entertainment (Cable/Satellite, Streaming Services)
- Insurance (Health, Auto, Home, Life)
- Housing (Rent, Mortgage, HOA Fees)
- Other Bills (Child Support, Alimony, Union Dues)

**Each category shows:**
- List of billers with "Pay" button
- Biller payment modal: amount, source account dropdown, payment date (now/scheduled), confirm

**Recent payments history section:**
- Table with: date, biller name, amount, source account, status

**Backend API:**
- `POST /api/payments/bill` — creates bill payment transfer record, deducts from selected account
- `GET /api/payments/bill/history` — recent bill payment history

**Request model:**
```json
{
  "from_account_id": "string",
  "biller_category": "string",
  "biller_name": "string",
  "amount": "number > 0",
  "payment_date": "datetime (optional, default now)"
}
```

### 7. Payments — Zelle (`/dashboard/payments/zelle`)

**Informational page:**
- Hero section: "Send Money Instantly with Zelle"
- How it works: 3-step illustrations (Enter recipient → Enter amount → Send)
- Features grid:
  - No fees for Radisson customers
  - Send to anyone with a US bank account
  - Money arrives in minutes
  - Works within Radisson app
- FAQ accordion:
  - What are the transfer limits?
  - How long does delivery take?
  - Can I cancel a transfer?
  - Is Zelle safe and secure?
- "Connect Zelle Account" CTA button

**Connect modal:**
- Phone number or email verification form
- Agreement checkbox
- Submit → stores Zelle enrollment in `connected_services` collection

**Backend API:**
- `POST /api/payments/zelle/connect` — stores Zelle enrollment status
- `GET /api/payments/zelle/status` — check connection status

### 8. Payments — CashApp (`/dashboard/payments/cashapp`)

**Informational page:**
- Hero section: "Link Your CashApp to Radisson Bank"
- Features grid with icons:
  - Send & Receive money instantly
  - Invest in stocks with as little as $1
  - Get paid up to 2 days early
  - Buy & sell Bitcoin
  - Cash Card with instant discounts
- How it works: step-by-step flow
- FAQ accordion:
  - How does linking work?
  - Are there fees?
  - What can I do with CashApp?
  - How do I unlink my account?
- "Connect CashApp" CTA button

**Connect modal:**
- CashApp $cashtag input
- Email or phone associated with CashApp account
- Agreement checkbox
- Submit → stores CashApp enrollment in `connected_services` collection

**Backend API:**
- `POST /api/payments/cashapp/connect` — stores CashApp enrollment status
- `GET /api/payments/cashapp/status` — check connection status

## Backend Data Models

### New MongoDB Collections

**`domestic_transfers`:**
```json
{
  "_id": "ObjectId",
  "transfer_id": "string (TXF-XXXXXXXX)",
  "user_id": "string",
  "from_account_id": "string",
  "to_routing_number": "string",
  "to_account_number": "string",
  "to_holder_name": "string",
  "amount": "number",
  "description": "string",
  "status": "string (pending, completed, failed)",
  "created_at": "datetime"
}
```

**`foreign_transfers`:**
```json
{
  "_id": "ObjectId",
  "transfer_id": "string (TXF-XXXXXXXX)",
  "user_id": "string",
  "from_account_id": "string",
  "recipient_name": "string",
  "recipient_bank_name": "string",
  "swift_code": "string",
  "iban": "string",
  "recipient_address": "object",
  "amount": "number",
  "currency": "string",
  "fee": "number (default 35)",
  "purpose": "string",
  "description": "string",
  "status": "string (pending, processing, completed, failed)",
  "created_at": "datetime"
}
```

**`bill_payments`:**
```json
{
  "_id": "ObjectId",
  "payment_id": "string (BP-XXXXXXXX)",
  "user_id": "string",
  "from_account_id": "string",
  "biller_category": "string",
  "biller_name": "string",
  "amount": "number",
  "payment_date": "datetime",
  "status": "string (pending, completed, failed)",
  "created_at": "datetime"
}
```

**`connected_services`:**
```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "service_type": "string (zelle, cashapp)",
  "status": "string (pending, active)",
  "connected_at": "datetime",
  "details": "object (cashtag, phone, email, etc.)"
}
```

### New API Routers

**`routers/transfers.py`:**
- `POST /api/transfers/domestic` — create domestic transfer
- `POST /api/transfers/foreign` — create foreign transfer
- `GET /api/transfers/domestic/history` — list domestic transfer history
- `GET /api/transfers/foreign/history` — list foreign transfer history

**`routers/payments.py`:**
- `POST /api/payments/bill` — create bill payment
- `GET /api/payments/bill/history` — list bill payment history
- `POST /api/payments/zelle/connect` — connect Zelle
- `GET /api/payments/zelle/status` — Zelle status
- `POST /api/payments/cashapp/connect` — connect CashApp
- `GET /api/payments/cashapp/status` — CashApp status

### New Template Views (in `template_views.py`)

| Route | Template |
|-------|----------|
| `/dashboard/transfers/domestic` | `dashboard/transfers/domestic.html` |
| `/dashboard/transfers/foreign` | `dashboard/transfers/foreign.html` |
| `/dashboard/loans/request` | `dashboard/loans/request.html` |
| `/dashboard/loans/track` | `dashboard/loans/track.html` |
| `/dashboard/credit-cards` | `dashboard/credit-cards.html` |
| `/dashboard/payments/bills` | `dashboard/payments/bills.html` |
| `/dashboard/payments/zelle` | `dashboard/payments/zelle.html` |
| `/dashboard/payments/cashapp` | `dashboard/payments/cashapp.html` |

All templates extend `dashboard_base.html`.

## Files to Create

- `backend/routers/transfers.py` — transfer API endpoints
- `backend/routers/payments.py` — payment API endpoints
- `backend/templates/dashboard/transfers/domestic.html`
- `backend/templates/dashboard/transfers/foreign.html`
- `backend/templates/dashboard/loans/request.html`
- `backend/templates/dashboard/loans/track.html`
- `backend/templates/dashboard/credit-cards.html`
- `backend/templates/dashboard/payments/bills.html`
- `backend/templates/dashboard/payments/zelle.html`
- `backend/templates/dashboard/payments/cashapp.html`

## Files to Modify

- `backend/main.py` — register new routers
- `backend/template_views.py` — add new route handlers
- `backend/templates/sidebar_nav.html` — restructure navigation with collapsible groups
- `backend/static/dashboard.css` — add styles for new components (collapsible sidebar, loan cards, transfer forms, Zelle/CashApp pages, credit card utilization bars)
- `backend/static/dashboard.js` — add JS for sidebar collapse/expand, modal forms, form validation, API calls

## Existing APIs Reused

- `GET /api/services/my-services` — enrolled accounts, credit cards, loans
- `GET /api/enroll/applications` — pending applications
- `POST /api/enroll/{type}` — loan and credit card enrollment
- `GET /api/transactions` — transaction history
- `POST /api/accounts/transfer` — internal transfers (for credit card payments)
