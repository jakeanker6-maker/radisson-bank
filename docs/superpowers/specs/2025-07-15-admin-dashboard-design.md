# Admin Dashboard Design Spec

## Overview

Full-featured admin dashboard for Radisson Bank with client management, wire transfers, balance modification, and notification capabilities. Requires admin authentication.

## Architecture

- **Backend**: FastAPI + MongoDB (extend existing `routers/admin.py`)
- **Templates**: Jinja2 (extend existing `templates/admin/` structure)
- **Auth**: Session-based (reuse existing `sessions` collection)
- **CSS**: Extend existing `dashboard.css`

## Sidebar Navigation

```
Dashboard (Overview)
Clients
  ├── Add Client
  ├── View Clients
  └── Client Details
Credit Account
Debit Account
Client Transfers
Admin Transfers
Modify Balance
Notifications
```

## Pages & API Endpoints

| Page | Route | API Endpoints |
|------|-------|--------------|
| Dashboard Overview | `/admin` | `GET /api/admin/stats` |
| Add Client | `/admin/clients/add` | `POST /api/admin/users` |
| View Clients | `/admin/clients` | `GET /api/admin/users` |
| Client Details | `/admin/clients/{id}` | `GET /api/admin/users/{id}` |
| Credit Account | `/admin/credit` | `POST /api/admin/transfers/credit` |
| Debit Account | `/admin/debit` | `POST /api/admin/transfers/debit` |
| Client Transfers | `/admin/client-transfers` | `GET/PUT/DELETE /api/admin/transfers/client` |
| Admin Transfers | `/admin/admin-transfers` | `GET/PUT/DELETE /api/admin/transfers/admin` |
| Modify Balance | `/admin/modify-balance` | `PUT /api/admin/accounts/{id}/balance` |
| Notifications | `/admin/notifications` | `POST /api/admin/notifications` |
| Admin Login | `/admin/login` | `POST /api/admin/auth/login` |

## MongoDB Collections

### wire_transfers
```json
{
  "_id": ObjectId,
  "transfer_id": "TXF-xxx",
  "type": "credit | debit",
  "source": "admin | client",
  "from_account_id": "RADxxxxxxxx",
  "to_account_id": "RADxxxxxxxx",
  "amount": 5000.00,
  "description": "string",
  "admin_id": "ObjectId",
  "user_id": "ObjectId",
  "status": "completed | pending | failed",
  "created_at": datetime,
  "updated_at": datetime
}
```

### notifications
```json
{
  "_id": ObjectId,
  "title": "string",
  "message": "string",
  "type": "info | warning | alert",
  "recipient_id": "ObjectId | null",
  "is_broadcast": false,
  "admin_id": "ObjectId",
  "read": false,
  "created_at": datetime
}
```

## Admin Authentication

- Login page at `/admin/login`
- Session cookie-based (reuse existing sessions collection)
- `get_current_admin_user` dependency on all admin API routes
- Redirect to `/admin/login` if unauthenticated
