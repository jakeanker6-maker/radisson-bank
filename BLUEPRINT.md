# Radisson Bank Bank Clone - Blueprint

## Table of Contents
1. [Overview](#overview)
2. [Project Structure](#project-structure)
3. [Tech Stack](#tech-stack)
4. [Backend Architecture](#backend-architecture)
5. [Frontend & Public Assets](#frontend--public-assets)
6. [UI/UX Design](#uiux-design)
7. [Functional Design](#functional-design)
8. [Routes & Endpoints](#routes--endpoints)
9. [Configuration](#configuration)

---

## Overview

This is a **full-service banking website clone** - a mirror of Truist Bank (rebranded as "Radisson Bank") created using HTTrack Website Copier. The site provides complete public banking services information including personal accounts, business banking, loans, mortgages, credit cards, and customer support.

**Key Metrics:**
- **818+ HTML pages** served with clean URLs
- **2 language variants**: English (www.truist.com) and Spanish (es.truist.com)
- **4 major content domains** across static subdirectories

---

## Project Structure

```
/home/taliban/websites/bank-clone/
├── app/                          # Python FastAPI application
│   ├── main.py                   # FastAPI app (249 lines)
│   ├── generate_routes.py        # Route generation script
│   ├── routes.json              # Route mappings (818 routes)
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment template
│   ├── run.sh                 # Startup script
│   ├── README.md              # Documentation
│   ├── QUICKSTART.md          # Quick start guide
│   └── venv/                  # Python virtual environment
├── public/                      # Static HTML files and assets
│   ├── index.html             # Root redirect page
│   ├── www.truist.com/       # Main English site (559 pages)
│   ├── es.truist.com/        # Spanish site (256 pages)
│   ├── static.truist.com/    # Static assets (images, PDFs)
│   ├── cdn.cookielaw.org/     # Cookie consent scripts
│   ├── assets.adobedtm.com/  # Adobe tag management
│   ├── dias.bank.truist.com/  # UI scripts
│   └── truist.mpeasylink.com/  # Marketing partner content
├── .claude/                   # Claude configuration
└── replace_text.py            # Utility script
```

---

## Tech Stack

### Backend
| Component | Technology | Version |
|-----------|------------|---------|
| Framework | FastAPI | 0.115.5 |
| Server | Uvicorn | 0.32.1 |
| Python | CPython | 3.13 |
| Multipart | python-multipart | 0.0.18 |

### Frontend (Static Mirror)
| Component | Technology | Notes |
|-----------|------------|-------|
| Content | HTTrack | Website copier mirror |
| Scripts | Adobe Launch | Tag management |
| Consent | OneTrust | Cookie consent |
| Fonts | Google Fonts + Custom | Source Sans 3, Truist Trio |
| Video | Wistia | Video hosting |

### Architecture Pattern
- **URL Rewriting**: Clean URLs without .html extensions
- **Subdomain Routing**: Virtual subdomain support via path routing
- **Static File Serving**: Direct serving of CSS, JS, images, fonts

---

## Backend Architecture

### main.py Components

**1. Route Loading** (`main.py:1-31`)
- Loads route mappings from `routes.json` at startup
- Organizes routes by: `MAIN_ROUTES` and `SUBDOMAIN_ROUTES`
- Creates FastAPI app with title "Radisson Bank"

**2. Host Subdomain Detection** (`main.py:33-52`)
```python
def get_host_subdomain(request):
    """Extract subdomain from request host header"""
```
- Analyzes `request.headers["host"]` for subdomain patterns
- Matches against predefined subdomain list
- Supports both full domains and localhost variants

**3. HTML File Serving** (`main.py:55-95`)
```python
def serve_html_file(file_path):
    """Serve HTML with path rewrites"""
```
- Sets proper `Content-Type: text/html`
- Rewrites relative paths:
  - `../domain.com/` → `/domain.com/`
  - Removes `.html` extensions from hrefs/src
- Handles directory traversal

**4. Route Handlers**

| Handler | Path | Function |
|---------|------|----------|
| Homepage | `GET /` | Serves www.truist.com/index.html |
| Catch-all | `GET /{full_path:path}` | Dynamic route resolution |
| Redirect | `GET /{path}.html` | 301 redirect to clean URL |

**5. Request Resolution Priority** (`main.py:124-227`)

1. Subdomain-specific routes (checked first)
2. Main routes (fallback)
3. Direct file lookup in www.truist.com
4. Directory index.html (final fallback)

**6. Static File Handling** (`main.py:140-177`)
- Media type detection by extension
- Domain-based path prefixes
- Case-insensitive matching
- Direct file streaming

### generate_routes.py Algorithm

1. **Scan**: Recursively find all `.html` files in `public/`
2. **Convert**: Remove `.html` extension to create URL paths
3. **Index Handling**: Map `index.html` to parent directory `/`
4. **Separate**: Categorize into main vs subdomain routes
5. **Output**: Write JSON mappings to `routes.json`

### routes.json Structure
```json
{
  "main_routes": {
    "/": "index.html",
    "/assets.adobedtm.com": "assets.adobedtm.com/index.html",
    "/cdn.cookielaw.org": "cdn.cookielaw.org/index.html"
  },
  "subdomain_routes": {
    "www.truist.com": ["checking/...", "credit-cards/...", ...],
    "es.truist.com": ["checking/...", "credit-cards/...", ...],
    "static.truist.com": [...],
    "cdn.cookielaw.org": [...]
  }
}
```

---

## Frontend & Public Assets

### Content Domains

| Domain | Pages | Content Type |
|--------|-------|--------------|
| www.truist.com | 559 | Main English banking site |
| es.truist.com | 256 | Spanish version |
| static.truist.com | ~10 | Images, PDFs, email templates |
| cdn.cookielaw.org | 1 | Cookie consent script |
| assets.adobedtm.com | 1 | Adobe Launch tag script |
| dias.bank.truist.com | 1 | UI JavaScript |

### www.truist.com Directory Structure
```
www.truist.com/
├── index.html                    # Homepage (270KB)
├── checking/                     # Checking accounts
│   ├── index.html
│   ├── truist-one-banking.html
│   ├── premier-checking.html
│   ├── confidence-banking.html
│   └── [...]
├── credit-cards/                 # Credit cards
│   ├── index.html
│   ├── enjoy-cash.html
│   ├── enjoy-beyond.html
│   ├── secured.html
│   └── [...]
├── savings/                      # Savings accounts
├── mortgage/                     # Home loans
├── loans/                        # Personal/auto loans
├── digital-banking/             # Online banking
├── small-business/               # Business banking
├── commercial-corporate-institutional/  # Commercial services
└── [additional categories...]
```

### es.truist.com Directory Structure
```
es.truist.com/
├── index.html                    # Spanish homepage (278KB)
├── checking/                    # Cuentas de cheques
├── credito/                     # Tarjetas de crédito
├── prestamos/                   # Préstamos
├── hipoteca/                    # Hipotecas
├── ahorros/                     # Ahorros
├── negocios-pequeños/            # Negocios
└── [Spanish equivalents...]
```

### Static Assets (static.truist.com/content/dam/)
```
static.truist.com/content/dam/
├���─ global-images/               # Shared imagery
├── truist-bank/                # Brand images
├── truist-email-repository/     # Email templates
└── truist-securities/        # Security-related assets
```

### External CDN Resources

| Resource | Domain | Purpose |
|----------|--------|---------|
| Cookie Consent | cdn.cookielaw.org | OneTrust SDK |
| Tag Management | assets.adobedtm.com | Adobe Launch |
| UI Scripts | dias.bank.truist.com | truist_common.js |
| Fonts | fonts.googleapis.com | Source Sans 3 |
| Video | fast.wistia.com | Video hosting |

---

## UI/UX Design

### Visual Design System

**Color Palette** (inferred from Truist brand)
- **Primary**: Crimson red (#B10000 approximate)
- **Secondary**: Navy dark blue
- **Accent**: Gold/yellow highlights
- **Neutral**: White, grays, blacks

**Typography**
| Font | Source | Usage |
|------|--------|-------|
| Source Sans 3 | Google Fonts | Body text, UI elements |
| Truist Trio | Custom (woff/woff2) | Headings, brand text |
| truist-icons | Custom icon font | UI icons |

**Font Weights**:
- Regular (400)
- Light (300)
- Bold (700)
- XBold (800)

### Layout Structure

**Page Template**:
```
┌─────────────────────────────────────┐
│  HEADER                             │
│  ┌───────────────────────────────┐  │
│  │ Logo │ Nav │ Search │ Login  │  │
│  └───────────────────────────────┘  │
├─────────────────────────────────────┤
│  HERO / BANNER                      │
│  ┌───────────────────────────────┐  │
│  │ Featured offer / CTA         │  │
│  └───────────────────────────────┘  │
├─────────────────────────────────────┤
│  MAIN CONTENT                       │
│  ┌──────┐ ┌──────┐ ┌──────┐     │
│  │ Card│ │ Card│ │ Card│     │
│  └──────┘ └──────┘ └──────┘     │
├─────────────────────────────────────┤
│  FOOTER                             │
│  ┌───────────────────────────────┐  │
│  │ Links │ Privacy │ Terms │ FDIC │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

### Responsive Design

- **Viewport Meta**: `<meta name="viewport" content="width=device-width, initial-scale=1"/>`
- **Approach**: Fluid/flexible grid
- **Mobile**: Touch-optimized navigation
- **Breakpoints**: Standard responsive (mobile, tablet, desktop)

### User Experience Patterns

| Feature | Implementation |
|---------|-------------|
| Clean URLs | No .html extension visible |
| Language Toggle | es.truist.com subdomain |
| Cookie Consent | OneTrust banner popup |
| Search | Site search functionality |
| Login | Prominent online banking login |
| Accessibility | Dedicated accessibility page |
| Mobile Nav | Hamburger menu on small screens |

---

## Functional Design

### Business Categories

**Personal Banking**
| Category | Pages | Products |
|----------|-------|----------|
| Checking | 11 | Truist One, Premier, Confidence |
| Savings | 6 | Savings, Money Market, HSA |
| Credit Cards | 7 | Enjoy Cash, Beyond, Secured |
| Mortgage | 4 | Home purchase, refinance |
| Loans | 6 | Auto, personal, student |

**Business Banking**
| Category | Pages | Services |
|----------|-------|----------|
| Small Business | 6 | Business accounts, loans |
| Commercial | ~50 | Corporate, institutional |

**Digital Services**
- Online banking login
- Mobile banking info
- Digital tools and features

**Support**
- Branch locator
- Contact forms
- Fraud prevention
- Disaster relief
- Payment relief options

### Key Features by Section

**Homepage (www.truist.com/index.html)**
- Hero banner with featured offer
- Quick access tiles (Checking, Cards, Loans, Mortgage)
- Prom login button
- Search bar
- Footer with links

**Checking Accounts**
- Product comparison
- Online application
- Fund transfer tools
- Overdraft protection

**Credit Cards**
- Card showcase images
- Reward programs
- Apply now CTAs
- Benefits summary

**Mortgage**
- Rate displays
- Loan calculators (embedded)
- Application forms
- Career info

---

## Routes & Endpoints

### Total Route Count: 818+

| Route Type | Count | Example |
|-----------|-------|---------|
| Main routes | 3 | /, /assets.adobedtm.com |
| www.truist.com | 559 | /, /checking, /credit-cards |
| es.truist.com | 256 | /, /cheques, /tarjetas |
| static.truist.com | ~10 | /content/dam/... |
| **Total** | **818+** | All served cleanly |

### URL Patterns

| Pattern | Example | Resolution |
|---------|---------|------------|
| Root | `/` | → www.truist.com/index.html |
| Section | `/checking` | → www.truist.com/checking/index.html |
| Product | `/checking/truist-one-banking` | → www.truist.com/checking/truist-one-banking.html |
| Spanish | `/es/checking` | → es.truist.com/checking/index.html |
| Static | `/content/dam/image.png` | → static.truist.com/content/dam/image.png |

### Server Endpoints

| Endpoint | Method | Response |
|----------|--------|----------|
| `/` | GET | HTML (homepage) |
| `/{path}` | GET | HTML (routed) |
| `/{path}` | GET | 301 (if .html requested) |
| `/*.{ext}` | GET | Static file (CSS/JS/img) |

---

## Configuration

### Environment Variables (.env.example)
```bash
HOST=0.0.0.0       # Bind address
PORT=8000          # Listen port
DEBUG=false        # Debug mode
RELOAD=false       # Auto-reload
PUBLIC_DIR=../public  # Static files location
```

### Dependencies (requirements.txt)
```
fastapi==0.115.5
uvicorn[standard]==0.32.1
python-multipart==0.0.18
```

### Startup (run.sh)
```bash
#!/bin/bash
# 1. Create venv if needed
# 2. Activate venv
# 3. Install dependencies
# 4. Generate routes (if needed)
# 5. run: python main.py
```

### Runtime Configuration
- **Bind**: `0.0.0.0:8000` (all interfaces, port 8000)
- **Workers**: Single Uvicorn worker
- **Startup Event**: Prints route counts to console

---

## Summary

This codebase implements a **complete banking website mirror** with:

1. **FastAPI Backend** - Clean URL routing, subdomain simulation
2. **818+ Static Pages** - Full Truist Bank clone via HTTrack
3. **Two Languages** - English and Spanish versions
4. **Static Assets** - Images, fonts, scripts via CDN
5. **URL Rewriting** - No .html extensions visible to users
6. **Subdomain Routing** - Virtual es.truist.com support

The stack is minimal but functional: Python 3.13 + FastAPI + Uvicorn serving static HTML that was captured via website copier. No database, no dynamic content generation, no authentication - purely a informational banking site mirror.