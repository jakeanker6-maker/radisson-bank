# Quick Start Guide

## Installation

1. **Install dependencies** (requires pip):
   ```bash
   pip install -r requirements.txt
   ```

   Or if you don't have pip:
   ```bash
   sudo apt install python3-pip
   pip install -r requirements.txt
   ```

## Running the Server

### Option 1: Using the run script (Recommended)
```bash
./run.sh
```

### Option 2: Direct Python execution
```bash
python3 main.py
```

### Option 3: Using uvicorn with auto-reload
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Accessing the Website

Once the server is running, you can access it at:

- **Homepage**: http://localhost:8000/
- **Any page**: http://localhost:8000/[path-without-.html]

### Example URLs

| Page Type | Clean URL | Original File |
|-----------|-----------|---------------|
| Homepage | http://localhost:8000/ | public/index.html |
| Checking | http://localhost:8000/checking/truist-one-banking | public/www.truist.com/checking/truist-one-banking.html |
| Mortgage | http://localhost:8000/mortgage/buy-home | public/www.truist.com/mortgage/buy-home.html |
| Loans | http://localhost:8000/loans/auto-loans | public/www.truist.com/loans/auto-loans.html |

## Features

✓ **818 pages** served with clean URLs (no .html extension)
✓ **Automatic subdomain handling** (www, es)
✓ **Static file serving** (CSS, JS, images, fonts, etc.)
✓ **Dynamic routing** based on file structure

## Troubleshooting

### Port already in use
If port 8000 is in use, you can change it:
```bash
uvicorn main:app --host 0.0.0.0 --port 3000
```

### Routes not found
Regenerate the routes:
```bash
python3 generate_routes.py
```

### Missing dependencies
Install all requirements:
```bash
pip install -r requirements.txt
```

## API Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Development

The application automatically:
- Detects HTML files in the public directory
- Generates clean routes (removes .html extension)
- Serves static assets (images, CSS, JS, fonts)
- Handles subdomain routing

No additional configuration needed!
