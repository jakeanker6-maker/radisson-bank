# Radisson Bank Website Server

A FastAPI application that serves the Radisson Bank banking website with clean URLs (without .html extensions).

## Features

- **Clean URLs**: All pages are accessible without .html extensions
  - Example: `/checking/truist-one-banking` instead of `/checking/truist-one-banking.html`
- **Subdomain Support**: Handles multiple subdomains (www.truist.com, es.truist.com, etc.)
- **Static File Serving**: Automatically serves CSS, JS, images, and other static assets
- **Dynamic Route Generation**: Routes are automatically generated from HTML files in the public directory

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Generate routes (if routes.json doesn't exist):
   ```bash
   python generate_routes.py
   ```

3. Run the server:
   ```bash
   python main.py
   ```

   Or using uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## Configuration

- **Port**: Default is 8000 (configurable in main.py)
- **Host**: Default is 0.0.0.0 (accessible from all interfaces)
- **Public Directory**: Located at `../public` relative to the app directory

## Routes

The application automatically creates routes for all HTML files found in the public directory:

- **Main routes**: 3 routes in the root public directory
- **www.truist.com**: 559 routes
- **es.truist.com**: 256 routes

Total: 818 HTML pages served with clean URLs

## API Documentation

Once running, visit:
- Interactive API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Development

To regenerate routes after adding/removing HTML files:
```bash
python generate_routes.py
```

Then restart the server.

## Examples

- Homepage: http://localhost:8000/
- Checking page: http://localhost:8000/checking/truist-one-banking
- Mortgage page: http://localhost:8000/mortgage/buy-home
- Spanish homepage: http://es.localhost:8000/

Note: For subdomain testing locally, you may need to add entries to /etc/hosts or use a service like localhost.run.
