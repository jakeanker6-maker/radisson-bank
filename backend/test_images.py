#!/usr/bin/env python3
"""Test image references for accessibility - local files only."""
import json
import os
from pathlib import Path


def test_local_image(base_dir, url):
    clean_url = url.lstrip('/')
    if '../' in clean_url:
        # Resolve relative paths
        parts = clean_url.split('/')
        resolved = []
        for part in parts:
            if part == '..':
                if resolved:
                    resolved.pop()
            else:
                resolved.append(part)
        clean_url = '/'.join(resolved)
    file_path = base_dir / clean_url
    return file_path.exists(), str(file_path)


def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')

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
            url = img['url']

            # Skip data URIs, empty, anchors
            if not url or url.startswith('data:') or url == '#':
                skipped.append({'page': page, 'url': url, 'type': 'skip'})
                continue

            # Skip external URLs
            if any(ext in url for ext in ['fonts.googleapis', 'code.jquery.com', 'unpkg.com',
                                          'doubleclick.net', 'googletagmanager.com', 'cookielaw.org',
                                          'fast.wistia.com', 'assets.adobedtm.com', 'ngrok']):
                skipped.append({'page': page, 'url': url, 'type': 'external'})
                continue

            # Skip remote HTTP URLs (we can't easily test these)
            if url.startswith('http'):
                skipped.append({'page': page, 'url': url, 'type': 'remote'})
                continue

            # Test local file
            exists, path = test_local_image(base_dir, url)
            record = {
                'page': page,
                'url': url,
                'line': img.get('line', 0),
                'resolved_path': path
            }

            if exists:
                working.append(record)
            else:
                broken.append(record)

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
    print(f"  Skipped (external/remote): {len(skipped)}")

    # Show broken by page
    pages = {}
    for item in broken:
        page = item['page']
        pages.setdefault(page, []).append(item)

    print(f"\nBroken images by page:")
    for page, items in sorted(pages.items()):
        print(f"  {page}: {len(items)} broken")


if __name__ == '__main__':
    main()
