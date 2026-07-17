#!/usr/bin/env python3
"""Replace broken image references with downloaded people images."""
import json
import re
from pathlib import Path


def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')

    with open('/home/taliban/websites/radisson-bank/backend/image_test_results.json') as f:
        data = json.load(f)

    with open('/home/taliban/websites/radisson-bank/backend/image_mapping.json') as f:
        mapping = json.load(f)

    broken = data['broken_details']
    available_images = mapping['downloaded']

    if not available_images:
        print("No downloaded images available!")
        return

    pages = {}
    for item in broken:
        page = item['page']
        pages.setdefault(page, []).append(item)

    replacements_made = 0

    for page, items in pages.items():
        filepath = base_dir / page
        if not filepath.exists():
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content

        for item in items:
            old_url = item['url']
            img_index = replacements_made % len(available_images)
            new_url = available_images[img_index]

            escaped_old = re.escape(old_url)

            content = re.sub(
                f'src="{escaped_old}"',
                f'src="{new_url}"',
                content
            )
            content = re.sub(
                f'data-src="{escaped_old}"',
                f'data-src="{new_url}"',
                content
            )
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
