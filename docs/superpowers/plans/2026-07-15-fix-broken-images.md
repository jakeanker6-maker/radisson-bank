# Fix Broken Image References Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Test all image references across the website and replace broken ones with downloaded stock images showing people.

**Architecture:** Python scripts to extract, test, and replace image references. Parallel subagents for batch processing of pages. Images sourced from Unsplash/Pexels free stock.

**Tech Stack:** Python 3, requests library, BeautifulSoup/lxml for HTML parsing, curl for downloads

---

### Task 1: Write Image Reference Extractor Script

**Files:**
- Create: `backend/extract_images.py`

- [ ] **Step 1: Create the extraction script**

```python
#!/usr/bin/env python3
"""Extract all image references from HTML pages."""
import os
import re
import json
from pathlib import Path
from html.parser import HTMLParser

class ImageExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.current_line = 0
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'img':
            src = attrs_dict.get('src', '')
            data_src = attrs_dict.get('data-src', '')
            if src and not src.startswith('data:'):
                self.images.append({'type': 'src', 'url': src, 'line': self.current_line})
            if data_src and not data_src.startswith('data:'):
                self.images.append({'type': 'data-src', 'url': data_src, 'line': self.current_line})

def extract_from_file(filepath):
    """Extract image references from a single HTML file."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Count lines for position tracking
    lines = content[:content.find('<img')] if '<img' in content else ''
    start_line = lines.count('\n') + 1
    
    extractor = ImageExtractor()
    try:
        extractor.feed(content)
    except:
        pass
    
    # Also extract background-image URLs
    bg_pattern = r'background-image:\s*url\(["\']?([^"\')\s]+)["\']?\)'
    for match in re.finditer(bg_pattern, content):
        url = match.group(1)
        if not url.startswith('data:'):
            extractor.images.append({'type': 'background', 'url': url, 'line': 0})
    
    return extractor.images

def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')
    
    # Pages to exclude
    exclude_patterns = [
        'finder/', 'finder7bcc.html', 'o.temp.html',
        'search.html', 'privacy.html', 'n.html', 'b.html',
        '{0}.html', '{1}.html', '{8}.html',
        'dashboard/', 'login', 'signup', 'enroll'
    ]
    
    all_references = {}
    
    for html_file in base_dir.rglob('*.html'):
        rel_path = html_file.relative_to(base_dir)
        rel_str = str(rel_path)
        
        # Skip excluded pages
        if any(excl in rel_str for excl in exclude_patterns):
            continue
        # Skip template fragments
        if rel_str.startswith('{') or rel_str.endswith('.html') and len(rel_str) < 15:
            if rel_str not in ['index.html', 'mortgage.html', 'small-business.html', 
                               'digital-banking.html', 'money-mindset.html', 'unstoppable.html',
                               'purpose.html', 'hsa-account.html', 'locations.html']:
                continue
        
        images = extract_from_file(html_file)
        if images:
            all_references[rel_str] = images
    
    # Save results
    output_path = '/home/taliban/websites/radisson-bank/backend/image_references.json'
    with open(output_path, 'w') as f:
        json.dump(all_references, f, indent=2)
    
    print(f"Extracted references from {len(all_references)} pages")
    total_refs = sum(len(imgs) for imgs in all_references.values())
    print(f"Total image references: {total_refs}")

if __name__ == '__main__':
    main()
```

- [ ] **Step 2: Run the extraction script**

Run: `cd /home/taliban/websites/radisson-bank/backend && python extract_images.py`
Expected: Output showing count of pages and references extracted

- [ ] **Step 3: Commit**

```bash
git add backend/extract_images.py
git commit -m "feat: add image reference extraction script"
```

---

### Task 2: Write Image Accessibility Test Script

**Files:**
- Create: `backend/test_images.py`

- [ ] **Step 1: Create the test script**

```python
#!/usr/bin/env python3
"""Test image references for accessibility."""
import json
import os
import requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

def test_local_image(base_dir, url):
    """Test if a local image file exists."""
    # Clean the URL
    clean_url = url.lstrip('/')
    file_path = base_dir / clean_url
    return file_path.exists(), str(file_path)

def test_remote_image(url, timeout=10):
    """Test if a remote image URL is accessible."""
    try:
        full_url = url if url.startswith('http') else f'https://www.truist.com/{url.lstrip("/")}'
        response = requests.head(full_url, timeout=timeout, allow_redirects=True)
        return response.status_code == 200, full_url
    except Exception as e:
        return False, str(e)

def test_image_reference(base_dir, ref):
    """Test a single image reference."""
    url = ref['url']
    
    # Skip data URIs and empty URLs
    if not url or url.startswith('data:') or url == '#':
        return True, url, 'skip'
    
    # Skip external URLs (fonts, CDNs we don't control)
    if 'fonts.googleapis' in url or 'code.jquery.com' in url:
        return True, url, 'external'
    
    # Determine if local or remote
    if url.startswith('/') or url.startswith('content/') or url.startswith('../'):
        exists, path = test_local_image(base_dir, url)
        return exists, path, 'local'
    elif url.startswith('http'):
        exists, path = test_remote_image(url)
        return exists, path, 'remote'
    else:
        # Relative path - treat as local
        exists, path = test_local_image(base_dir, url)
        return exists, path, 'local'

def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')
    
    # Load extracted references
    refs_path = '/home/taliban/websites/radisson-bank/backend/image_references.json'
    with open(refs_path) as f:
        all_refs = json.load(f)
    
    broken = []
    working = []
    skipped = []
    
    total = sum(len(imgs) for imgs in all_refs.values())
    processed = 0
    
    for page, images in all_refs.items():
        for img in images:
            processed += 1
            exists, path, ref_type = test_image_reference(base_dir, img)
            
            record = {
                'page': page,
                'url': img['url'],
                'type': img['type'],
                'line': img.get('line', 0),
                'ref_type': ref_type,
                'resolved_path': path
            }
            
            if ref_type == 'skip':
                skipped.append(record)
            elif exists:
                working.append(record)
            else:
                broken.append(record)
            
            if processed % 50 == 0:
                print(f"Processed {processed}/{total}...")
    
    # Save results
    results = {
        'total': total,
        'working': len(working),
        'broken': len(broken),
        'skipped': len(skipped),
        'broken_details': broken
    }
    
    output_path = '/home/taliban/websites/radisson-bank/backend/image_test_results.json'
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults:")
    print(f"  Total: {total}")
    print(f"  Working: {len(working)}")
    print(f"  Broken: {len(broken)}")
    print(f"  Skipped: {len(skipped)}")

if __name__ == '__main__':
    main()
```

- [ ] **Step 2: Run the test script**

Run: `cd /home/taliban/websites/radisson-bank/backend && python test_images.py`
Expected: Results summary showing working/broken counts

- [ ] **Step 3: Commit**

```bash
git add backend/test_images.py
git commit -m "feat: add image accessibility test script"
```

---

### Task 3: Run Tests and Generate Broken Images Report

**Files:**
- Read: `backend/image_test_results.json` (generated)

- [ ] **Step 1: Execute tests and review results**

Run: `cd /home/taliban/websites/radisson-bank/backend && python test_images.py && cat image_test_results.json | python -m json.tool | head -50`

- [ ] **Step 2: Analyze broken images by page and context**

```bash
cd /home/taliban/websites/radisson-bank/backend
python -c "
import json
with open('image_test_results.json') as f:
    data = json.load(f)
print(f'Broken images: {data[\"broken\"]}')
print(f'\nBy page:')
pages = {}
for item in data['broken_details']:
    page = item['page']
    pages.setdefault(page, []).append(item)
for page, items in sorted(pages.items()):
    print(f'  {page}: {len(items)} broken')
"
```

---

### Task 4: Download People Images from Stock Sites

**Files:**
- Create: `backend/download_images.py`
- Create: `www.truist.com/content/dam/people-images/` (directory)

- [ ] **Step 1: Create download script**

```python
#!/usr/bin/env python3
"""Download people images for broken references."""
import json
import os
import requests
from pathlib import Path

# Unsplash source URLs (free, no API key needed)
PEOPLE_IMAGES = [
    # Business/Professional
    "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=800",  # Business person
    "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=800",  # Woman professional
    "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800",  # Man portrait
    "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=800",  # Business woman
    "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=800",  # Professional man
    
    # Families/Customers
    "https://images.unsplash.com/photo-1591474200742-8e512e6f98f8?w=800",  # Family
    "https://images.unsplash.com/photo-1581579438747-1dc8d17bbce4?w=800",  # Couple
    "https://images.unsplash.com/photo-1609220136736-443140cffec6?w=800",  # Family at home
    
    # Banking/Finance
    "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800",  # Financial charts
    "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800",  # Data analysis
    "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800",  # Laptop work
    
    # Mobile/Tech
    "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800",  # Phone use
    "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800",  # Mobile banking
    
    # Community
    "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800",  # Group of friends
    "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800",  # Team collaboration
    
    # Homes/Real Estate
    "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800",  # Dream home
    "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800",  # Modern home
    
    # Cards/Payments
    "https://images.unsplash.com/photo-1556742393-d75f468bfcb0?w=800",  # Credit card
    "https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800",  # Online payment
]

def download_image(url, save_path):
    """Download an image from URL."""
    try:
        response = requests.get(url, timeout=30, stream=True)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(8192):
                    f.write(chunk)
            return True
    except Exception as e:
        print(f"  Failed: {e}")
    return False

def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')
    save_dir = base_dir / 'content/dam/people-images'
    save_dir.mkdir(parents=True, exist_ok=True)
    
    # Load broken images
    with open('/home/taliban/websites/radisson-bank/backend/image_test_results.json') as f:
        data = json.load(f)
    
    broken = data['broken_details']
    print(f"Need to replace {len(broken)} broken images")
    
    # Download images
    downloaded = []
    for i, url in enumerate(PEOPLE_IMAGES):
        filename = f'people-{i+1:03d}.jpg'
        save_path = save_dir / filename
        
        if save_path.exists():
            print(f"  Already exists: {filename}")
            downloaded.append(str(save_path.relative_to(base_dir)))
            continue
        
        print(f"  Downloading: {filename}")
        if download_image(url, save_path):
            downloaded.append(str(save_path.relative_to(base_dir)))
            print(f"  Saved: {filename}")
        else:
            print(f"  Failed: {filename}")
    
    # Save mapping
    mapping = {
        'downloaded': downloaded,
        'broken_count': len(broken),
        'downloaded_count': len(downloaded)
    }
    
    with open('/home/taliban/websites/radisson-bank/backend/image_mapping.json', 'w') as f:
        json.dump(mapping, f, indent=2)
    
    print(f"\nDownloaded {len(downloaded)} images")

if __name__ == '__main__':
    main()
```

- [ ] **Step 2: Run the download script**

Run: `cd /home/taliban/websites/radisson-bank/backend && python download_images.py`
Expected: Images downloaded to `www.truist.com/content/dam/people-images/`

- [ ] **Step 3: Commit**

```bash
git add backend/download_images.py backend/image_mapping.json
git commit -m "feat: add people image download script"
```

---

### Task 5: Create Replacement Script

**Files:**
- Create: `backend/replace_images.py`

- [ ] **Step 1: Create the replacement script**

```python
#!/usr/bin/env python3
"""Replace broken image references with downloaded people images."""
import json
import re
from pathlib import Path

def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')
    
    # Load broken images
    with open('/home/taliban/websites/radisson-bank/backend/image_test_results.json') as f:
        data = json.load(f)
    
    # Load downloaded images mapping
    with open('/home/taliban/websites/radisson-bank/backend/image_mapping.json') as f:
        mapping = json.load(f)
    
    broken = data['broken_details']
    available_images = mapping['downloaded']
    
    if not available_images:
        print("No downloaded images available!")
        return
    
    # Group broken by page
    pages = {}
    for item in broken:
        page = item['page']
        pages.setdefault(page, []).append(item)
    
    replacements_made = 0
    
    for page, items in pages.items():
        filepath = base_dir / page
        if not filepath.exists():
            print(f"Skipping {page} - file not found")
            continue
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        for item in items:
            old_url = item['url']
            # Assign image round-robin
            img_index = replacements_made % len(available_images)
            new_url = available_images[img_index]
            
            # Escape special regex characters in old URL
            escaped_old = re.escape(old_url)
            
            # Replace in src attributes
            content = re.sub(
                f'src="{escaped_old}"',
                f'src="{new_url}"',
                content
            )
            # Replace in data-src attributes
            content = re.sub(
                f'data-src="{escaped_old}"',
                f'data-src="{new_url}"',
                content
            )
            # Replace in background-image CSS
            content = re.sub(
                f'url\\(["\']?{escaped_old}["\']?\\)',
                f'url("{new_url}")',
                content
            )
            
            replacements_made += 1
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Updated {page}: {len(items)} replacements")
    
    print(f"\nTotal replacements: {replacements_made}")

if __name__ == '__main__':
    main()
```

- [ ] **Step 2: Run the replacement script**

Run: `cd /home/taliban/websites/radisson-bank/backend && python replace_images.py`
Expected: HTML files updated with new image references

- [ ] **Step 3: Commit**

```bash
git add backend/replace_images.py
git commit -m "feat: add image replacement script"
```

---

### Task 6: Verify All Images Load

**Files:**
- Read: `backend/image_test_results.json` (re-run)

- [ ] **Step 1: Re-run tests to verify fixes**

Run: `cd /home/taliban/websites/radisson-bank/backend && python test_images.py`
Expected: Broken count should be 0 or significantly reduced

- [ ] **Step 2: Manual verification of homepage hero section**

Check that the hero section image (next to sign-in form) loads correctly by verifying the file exists at the referenced path.

- [ ] **Step 3: Final commit**

```bash
git add -A
git commit -m "fix: replace all broken image references with people images"
```

---

## Execution Options

**Two execution options:**

**1. Subagent-Driven (recommended)** - Dispatch fresh subagents for batch processing of pages, review between tasks

**2. Inline Execution** - Execute tasks sequentially in this session

Which approach?
