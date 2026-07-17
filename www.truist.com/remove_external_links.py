#!/usr/bin/env python3
import re
import os
from pathlib import Path

def remove_external_links(content):
    # Track if we made changes
    original = content
    
    # Pattern to match all external truist links (both http and https)
    # This regex matches <a> tags with external truist.com hrefs and extracts all inner content
    # Uses a non-greedy match to handle nested tags properly
    pattern = r'<a([^>]*?)href="https?://(?:www\.)?truist\.com/[^"]*"([^>]*?)>([\s\S]*?)</a>'
    
    # Replace with just the text content (no hyperlink)
    def replace_link(match):
        inner_content = match.group(3)
        # Strip any leading whitespace/newlines but keep the content
        inner_content = inner_content.strip()
        return inner_content
    
    new_content = re.sub(pattern, replace_link, content)
    return new_content

def process_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        new_content = remove_external_links(content)
        
        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    html_dir = Path('.')
    modified_count = 0
    total_files = 0
    
    for filepath in html_dir.rglob('*.html'):
        total_files += 1
        if process_file(filepath):
            modified_count += 1
            print(f"Modified: {filepath}")
    
    print(f"\nSummary: Modified {modified_count} out of {total_files} HTML files")

if __name__ == '__main__':
    main()