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

    def handle_data(self, data):
        self.current_line += data.count('\n')


def extract_from_file(filepath):
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    extractor = ImageExtractor()
    try:
        extractor.feed(content)
    except Exception:
        pass

    bg_pattern = r'background-image:\s*url\(["\']?([^"\')\s]+)["\']?\)'
    for match in re.finditer(bg_pattern, content):
        url = match.group(1)
        if not url.startswith('data:'):
            extractor.images.append({'type': 'background', 'url': url, 'line': 0})

    return extractor.images


def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')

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

        if any(excl in rel_str for excl in exclude_patterns):
            continue
        if rel_str.startswith('{'):
            continue

        images = extract_from_file(html_file)
        if images:
            all_references[rel_str] = images

    output_path = '/home/taliban/websites/radisson-bank/backend/image_references.json'
    with open(output_path, 'w') as f:
        json.dump(all_references, f, indent=2)

    print(f"Extracted references from {len(all_references)} pages")
    total_refs = sum(len(imgs) for imgs in all_references.values())
    print(f"Total image references: {total_refs}")


if __name__ == '__main__':
    main()
