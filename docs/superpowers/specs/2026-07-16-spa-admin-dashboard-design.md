# SPA Admin Dashboard with Skeleton Loaders

**Date:** 2026-07-16
**Status:** Approved
**Scope:** Hybrid SPA navigation + skeleton loaders for all 8 admin dashboard tabs

---

## Problem

Every sidebar click triggers a full page load (server-side rendering + HTML transfer + browser repaint). Users perceive this as slow, especially for data-heavy tabs like Clients and Transfers.

## Solution

Convert sidebar navigation to intercept clicks and load tab content via AJAX, rendering client-side. Show skeleton loaders during fetch. Keep server-side routes as fallback for direct URL access and page refresh.

---

## Architecture

### New Files
- `static/admin-spa.js` — SPA controller (intercept clicks, fetch data, render, history)

### Modified Files
- `static/dashboard.css` — Extended skeleton loader classes
- `templates/dashboard_base.html` — Include `admin-spa.js` for admin views

### Unchanged
- All server-side template routes in `template_views.py`
- All API endpoints in `routers/admin.py` and `routers/admin_transfers.py`
- Login/auth flow
- Sidebar collapse/expand behavior

---

## How It Works

### Navigation Flow

1. User clicks sidebar link (e.g. "Clients")
2. `admin-spa.js` intercepts click via delegated event listener on sidebar
3. `e.preventDefault()` stops full page navigation
4. Skeleton loader shown in `#-truistadmin-content` (main content area)
5. `history.pushState()` updates browser URL
6. API endpoint fetched via `fetch()`
7. Response rendered into content area, replacing skeleton
8. Active state updated on sidebar link

### Direct URL Access / Page Refresh

Server still renders full page via existing template routes. After initial load, `admin-spa.js` initializes and subsequent sidebar clicks use AJAX. This is the hybrid approach — no breaking changes.

### Fallback

If JS fails to load, sidebar links work as normal full page navigations (existing behavior).

---

## Tab Specifications

### Dashboard (`/admin`)
- **API:** `GET /api/admin/stats`
- **Skeleton:** 4 stat card rectangles + 6 quick-link card rectangles + 3 stat row items
- **Render:** Stats grid + quick links grid + additional stats row

### Clients (`/admin/clients`)
- **API:** `GET /api/admin/users?limit=50`
- **Skeleton:** Table with header bar + 8 rows (avatar circle + 5 text bars each)
- **Render:** Full clients table with avatar, name, email, password status, 2FA, balances, actions
- **Sub-tabs:** Add Client (`/admin/clients/add`) and Client Detail (`/admin/clients/{id}`) stay as full page loads (they're separate pages, not tab content)

### Credit Account (`/admin/credit`)
- **API:** None (static form)
- **Skeleton:** 7 field input bars + button bar
- **Render:** Credit form with all transaction fields

### Debit Account (`/admin/debit`)
- **API:** None (static form)
- **Skeleton:** 7 field input bars + button bar
- **Render:** Debit form with all transaction fields

### Client Transfers (`/admin/client-transfers`)
- **API:** `GET /api/admin/transfers/client`
- **Skeleton:** Table with header bar + 6 rows
- **Render:** Transfers table with all fields

### Admin Transfers (`/admin/admin-transfers`)
- **API:** `GET /api/admin/transfers/admin`
- **Skeleton:** Table with header bar + 6 rows
- **Render:** Transfers table with all fields

### Modify Balance (`/admin/modify-balance`)
- **API:** None (static form)
- **Skeleton:** 5 field input bars + button bar
- **Render:** Balance modification form

### Notifications (`/admin/notifications`)
- **API:** `GET /api/admin/notifications` + `GET /api/admin/notifications/stats`
- **Skeleton:** 4 notification card skeletons (icon circle + 2 text bars each)
- **Render:** Notification cards + stats summary + send form

---

## Skeleton Loader Components

All skeletons use the existing `.-truistskeleton-loader` shimmer animation (1.5s infinite, `#f0f0f0` → `#e0e0e0` gradient).

### CSS Classes to Add

```
.-truist-skeleton-stat-card    — 80px height, rounded, flex with icon circle + text bars
.-truist-skeleton-table        — table layout skeleton
.-truist-skeleton-table-row    — single table row with avatar + text bars
.-truist-skeleton-form         — form layout skeleton with field bars
.-truist-skeleton-card         — notification card skeleton with icon + text
.-truist-skeleton-quick-link   — quick link card skeleton
```

---

## Error Handling

| Scenario | Behavior |
|----------|----------|
| API timeout (10s) | Show "Request timed out" with retry button |
| 401/403 response | Redirect to `/admin/login` |
| Network error | Show "Connection lost" with retry button |
| Empty data | Show "No data found" empty state |

---

## JS Structure (`admin-spa.js`)

```javascript
// Module structure
const AdminSPA = {
    contentEl: null,        // #-truistadmin-content
    currentView: null,
    
    init()                 // Bind sidebar click handlers, check if SPA eligible
    interceptClick(e)      // Prevent default, trigger SPA navigation
    navigateTo(view)       // Main navigation handler
    showSkeleton(view)     // Insert skeleton HTML for the view
    fetchAndRender(view)   // Fetch API, render content
    renderDashboard(data)  // Render dashboard tab
    renderClients(data)    // Render clients tab
    renderCreditForm()     // Render credit form
    renderDebitForm()      // Render debit form
    renderTransfers(data, type) // Render transfers tab
    renderModifyBalanceForm()   // Render modify balance form
    renderNotifications(data)   // Render notifications tab
    showError(message)     // Show error state with retry
    updateActiveState(view) // Update sidebar active link
}
```

---

## Performance Considerations

- Skeleton loaders shown instantly (no delay) — gives immediate visual feedback
- API calls are typically <200ms on local/Atlas — skeleton visible for brief moment
- `history.pushState` is instant — no page flicker
- Form tabs have no fetch delay — skeleton shown for ~50ms just for consistency
- First load still server-rendered — no SPA initialization delay on initial page

---

## Testing

1. Click each sidebar tab — verify skeleton shows, content loads, URL updates
2. Use browser back/forward — verify history works
3. Direct URL access (e.g. `/admin/clients`) — verify full page loads, SPA takes over
4. Page refresh on any tab — verify server renders full page
5. API error simulation — verify error state with retry
6. 401 test — verify redirect to login
