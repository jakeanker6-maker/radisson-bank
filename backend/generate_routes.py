#!/usr/bin/env python3
"""
Script to scan all HTML files in the public directory and generate route mappings.
"""
import os
import json
from pathlib import Path
from collections import defaultdict

def generate_routes():
    """Generate route mappings for all HTML files in public directory."""
    public_dir = Path("../public")
    html_files = sorted(public_dir.rglob("*.html"))

    routes = {}
    subdomain_routes = defaultdict(list)

    for html_file in html_files:
        # Get relative path from public directory
        rel_path = html_file.relative_to(public_dir)
        rel_path_str = str(rel_path)

        # Convert file path to route
        # Remove .html extension and convert to route format
        route_path = rel_path_str.replace('.html', '')

        # Handle index files - map to directory root
        if route_path.endswith('/index') or route_path == 'index':
            route_path = route_path.replace('/index', '').replace('index', '')
            if not route_path:
                route_path = '/'
            elif not route_path.startswith('/'):
                route_path = '/' + route_path
        else:
            if not route_path.startswith('/'):
                route_path = '/' + route_path

        # Store the mapping
        file_path = str(rel_path)

        # Check if this is a subdomain-specific file
        parts = rel_path.parts
        if len(parts) > 0:
            first_part = parts[0]
            # Check if first part looks like a domain (contains dots)
            if '.' in first_part and 'truist.com' in first_part.lower():
                subdomain = first_part
                # Create route without subdomain prefix
                route_without_subdomain = '/' + '/'.join(parts[1:]).replace('.html', '')
                if route_without_subdomain.endswith('/index'):
                    route_without_subdomain = route_without_subdomain.replace('/index', '') or '/'

                subdomain_routes[subdomain].append({
                    'route': route_without_subdomain,
                    'file': file_path
                })
            else:
                routes[route_path] = file_path
        else:
            routes[route_path] = file_path

    return routes, subdomain_routes

if __name__ == "__main__":
    routes, subdomain_routes = generate_routes()

    print(f"Total main routes: {len(routes)}")
    print(f"Total subdomains: {len(subdomain_routes)}")
    for subdomain, route_list in subdomain_routes.items():
        print(f"  {subdomain}: {len(route_list)} routes")

    # Save to JSON file
    output = {
        'main_routes': routes,
        'subdomain_routes': {k: v for k, v in subdomain_routes.items()}
    }

    with open('routes.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("\nRoutes saved to routes.json")
