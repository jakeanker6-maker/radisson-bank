#!/usr/bin/env python3
"""
FastAPI application to serve the Radisson Bank website with clean URLs.
"""
import json
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from dashboard import router as dashboard_router
from template_views import router as template_views_router
from database import db
from routers.auth import router as auth_router
from routers.account import router as account_router
from routers.accounts import router as accounts_router
from routers.enroll import router as enroll_router
from routers.services import router as services_router
from routers.transactions import router as transactions_router
from routers.admin import router as admin_router
from routers.transfers import router as transfers_router
from routers.payments import router as payments_router
from routers.admin_transfers import router as admin_transfers_router


# Load route mappings
with open('routes.json', 'r') as f:
    route_data = json.load(f)

MAIN_ROUTES = route_data['main_routes']
SUBDOMAIN_ROUTES = route_data['subdomain_routes']

# Initialize FastAPI app
app = FastAPI(
    title="Radisson Bank",
    description="banking website with clean URLs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard_router, tags=["dashboard"])
app.include_router(template_views_router, tags=["dashboard_views"])
app.include_router(auth_router, tags=["auth"])
app.include_router(account_router, tags=["account"])
app.include_router(accounts_router, tags=["accounts"])
app.include_router(enroll_router, tags=["enrollment"])
app.include_router(services_router, tags=["services"])
app.include_router(transactions_router, tags=["transactions"])
app.include_router(admin_router, tags=["admin"])
app.include_router(transfers_router, tags=["transfers"])
app.include_router(payments_router, tags=["payments"])
app.include_router(admin_transfers_router, tags=["admin-transfers"])


@app.on_event("startup")
async def startup_event():
    await db.connect()


@app.on_event("shutdown")
async def shutdown_event():
    await db.disconnect()


# Mount static files for dashboard
app.mount("/site/dashboard", StaticFiles(directory="../www.truist.com/dashboard"), name="dashboard_static")
app.mount("/content", StaticFiles(directory="../www.truist.com/content"), name="content_static")
app.mount("/static", StaticFiles(directory="static"), name="static")

PUBLIC_DIR = Path("/home/taliban/websites/radisson-bank/www.truist.com")


def get_host_subdomain(request: Request) -> Optional[str]:
    """Extract subdomain from request host."""
    host = request.headers.get("host", "").split(":")[0]

    # Check if this matches any of our subdomain patterns
    for subdomain in SUBDOMAIN_ROUTES.keys():
        # Match both full domain and localhost patterns
        if host == subdomain or host.startswith(f"{subdomain.split('.')[0]}."):
            return subdomain

    # Check for simple subdomain patterns (e.g., www, es)
    parts = host.split('.')
    if len(parts) >= 2:
        subdomain_prefix = parts[0]
        # Try to find matching subdomain
        for subdomain in SUBDOMAIN_ROUTES.keys():
            if subdomain.startswith(f"{subdomain_prefix}."):
                return subdomain

    return None


def serve_html_file(file_path: str) -> HTMLResponse:
    """Serve an HTML file with proper content type and fix resource paths."""
    full_path = PUBLIC_DIR / file_path

    if not full_path.exists():
        raise HTTPException(status_code=404, detail="Page not found")

    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Fix relative paths for resources
    import re

    # Fix all ../ references that point to domain directories
    content = re.sub(r'(href|src|content|data-src)="\.\./', r'\1="/', content)

    # Fix relative paths that don't start with / or http
    content = re.sub(r'(href|src)="(?!(/|http|//|#))', r'\1="/', content)

    # Fix relative paths and remove .html extensions for clean URLs
    content = re.sub(
        r'(href)="([^"#/][^"]*?)\.html"',
        r'\1="/\2"',
        content
    )

    content = re.sub(
        r'(href)="([a-zA-Z][^":/]*?/[^"]*?)\.html"',
        lambda m: m.group(1) + '="/' + m.group(2) + '"',
        content
    )

    content = re.sub(
        r'(href)="([a-zA-Z][a-zA-Z0-9-]+)"(?=[^"]*">)',
        r'\1="/\2"',
        content
    )

    # Fix logo.svg references to use the copied Radisson logo
    content = re.sub(
        r'(src|href)="(/[^"]*?)logo\.svg"',
        r'\1="/content/dam/global-images/truist-logo.svg"',
        content
    )
    content = re.sub(
        r'(src|href)="(/[^"]*?)truist-logo\.svg"',
        r'\1="/content/dam/global-images/truist-logo.svg"',
        content
    )
    content = re.sub(
        r'(src|href)="(/[^"]*?)truist-logo-purple\.svg"',
        r'\1="/content/dam/global-images/truist-logo.svg"',
        content
    )

    return HTMLResponse(content=content)


# Login form is on the homepage


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the homepage from root directory."""
    # Serve from www.truist.com index.html
    root_index = PUBLIC_DIR / 'index.html'
    if root_index.exists():
        return serve_html_file('index.html')
    
    raise HTTPException(status_code=404, detail="Homepage not found")


@app.get("/{full_path:path}", response_class=HTMLResponse)
async def serve_page(full_path: str, request: Request):
    """
    Dynamic route handler for all pages.
    Serves HTML files from root without .html extension in URL.
    """
    # Normalize path
    if not full_path.startswith('/'):
        full_path = '/' + full_path

    # If URL ends with .html, redirect to clean URL
    if full_path.endswith('.html'):
        clean_url = full_path[:-5]
        return RedirectResponse(url=clean_url, status_code=301)

    # Redirect short URLs to full credit-cards URLs
    short_to_full = {
        '/future': '/credit-cards/future',
        '/enjoy-beyond': '/credit-cards/enjoy-beyond',
        '/enjoy-travel': '/credit-cards/enjoy-travel',
        '/enjoy-cash': '/credit-cards/enjoy-cash',
        '/enjoy-cash-secured': '/credit-cards/enjoy-cash-secured',
    }
    if full_path in short_to_full:
        return RedirectResponse(url=short_to_full[full_path], status_code=301)

    # Check if this is a static file request (has extension other than .html)
    if '.' in full_path.split('/')[-1] and not full_path.endswith('.html'):
        clean_path = full_path.lstrip('/')
        
        # Try static file in PUBLIC_DIR
        file_path = PUBLIC_DIR / clean_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        
        raise HTTPException(status_code=404, detail="File not found")

    # This is a page request - look up in routes
    clean_path = full_path.lstrip('/')
    
    # Try www.truist.com directory (PUBLIC_DIR is now www.truist.com)
    html_file = PUBLIC_DIR / (clean_path + '.html')
    if html_file.exists():
        return serve_html_file(f'{clean_path}.html')

    # Try as directory with index.html
    index_file = PUBLIC_DIR / clean_path / 'index.html'
    if index_file.exists():
        return serve_html_file(f'{clean_path}/index.html')

    raise HTTPException(status_code=404, detail="Page not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8069, log_level="info")