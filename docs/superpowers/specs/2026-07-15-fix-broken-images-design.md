# Fix Broken Image References - Design Spec

## Goal
Test all image references across the website (excluding dashboard, login, signup pages) and replace broken references with downloaded stock images showing **people** (banking context).

## Pages to Process
All HTML pages in `www.truist.com/` excluding:
- `finder.html`, `finder/*.html` (branch/ATM finders)
- `finder7bcc.html`, `o.temp.html` (utility/temp)
- `search.html`, `privacy.html`, `n.html`, `b.html` (utility)
- `{0}.html`, `{1}.html`, `{8}.html` (template fragments)
- Dashboard, login, signup pages (not present in www.truist.com)

## Approach: Parallel Batch Processing

### Step 1: Extract Image References
- Script to parse each HTML page for `<img>` tags
- Extract `src`, `data-src`, and `background-image` URLs
- Normalize relative paths to absolute

### Step 2: Test Accessibility
- For local paths: check file existence in `www.truist.com/`
- For remote URLs: HTTP HEAD request to verify 200 status
- Flag broken references with page location and line number

### Step 3: Download Replacements
- Source: Unsplash/Pexels free stock images
- Theme: People in banking/financial contexts (customers, advisors, families, professionals)
- Save to: `www.truist.com/content/dam/global-images/` with descriptive filenames
- Each broken reference gets a unique, contextually appropriate people image

### Step 4: Replace References
- Update `src` and `data-src` attributes to point to new local images
- Maintain existing CSS classes and lazy-loading patterns
- Ensure all images load on page load (no lazy-load issues)

## Image Mapping Strategy
Map broken references to people images based on section context:
- Hero/banner sections → diverse people, families, customers
- Product sections → people using services (cards, phones, offices)
- About/purpose sections → community, teamwork imagery
- Financial sections → advisors, consultations, meetings
- Generic/decorative → professional people portraits

## Verification
After replacement, re-test all image references to confirm 100% load rate.
