#!/usr/bin/env python3
"""Download people images for broken references."""
import json
import os
import requests
from pathlib import Path


PEOPLE_IMAGES = [
    # Business/Professional people
    ("business-person-1.jpg", "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=800"),
    ("business-woman-1.jpg", "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=800"),
    ("professional-man-1.jpg", "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800"),
    ("business-woman-2.jpg", "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=800"),
    ("professional-man-2.jpg", "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=800"),
    ("business-team-1.jpg", "https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=800"),
    ("business-meeting-1.jpg", "https://images.unsplash.com/photo-1552664730-d307ca884978?w=800"),
    ("office-worker-1.jpg", "https://images.unsplash.com/photo-1573497019236-17f8177b81e8?w=800"),
    ("business-woman-3.jpg", "https://images.unsplash.com/photo-1580894732444-8ecded7900cd?w=800"),
    ("professional-man-3.jpg", "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=800"),
    
    # Families/Customers
    ("family-1.jpg", "https://images.unsplash.com/photo-1591474200742-8e512e6f98f8?w=800"),
    ("couple-1.jpg", "https://images.unsplash.com/photo-1581579438747-1dc8d17bbce4?w=800"),
    ("family-home-1.jpg", "https://images.unsplash.com/photo-1609220136736-443140cffec6?w=800"),
    ("family-2.jpg", "https://images.unsplash.com/photo-1511895426328-dc8714191300?w=800"),
    ("couple-2.jpg", "https://images.unsplash.com/photo-1516589178581-6cd7833ae3b2?w=800"),
    ("family-3.jpg", "https://images.unsplash.com/photo-1536640712-4d4c36ff0e4e?w=800"),
    ("parents-kids-1.jpg", "https://images.unsplash.com/photo-1476234251651-f353703a034d?w=800"),
    ("family-dinner-1.jpg", "https://images.unsplash.com/photo-1511895426328-dc8714191300?w=800"),
    ("couple-home-1.jpg", "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800"),
    ("family-walking-1.jpg", "https://images.unsplash.com/photo-1475137979732-b349acb6b7e3?w=800"),
    
    # Financial/Banking contexts
    ("financial-advisor-1.jpg", "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800"),
    ("financial-planning-1.jpg", "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800"),
    ("laptop-work-1.jpg", "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800"),
    ("consultation-1.jpg", "https://images.unsplash.com/photo-1573164713714-d95e436ab8d6?w=800"),
    ("advisor-meeting-1.jpg", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800"),
    ("business-analytics-1.jpg", "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800"),
    ("financial-report-1.jpg", "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800"),
    ("calculator-finance-1.jpg", "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800"),
    ("investment-meeting-1.jpg", "https://images.unsplash.com/photo-1573164713714-d95e436ab8d6?w=800"),
    ("banking-advisor-1.jpg", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800"),
    
    # Mobile/Tech
    ("phone-use-1.jpg", "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800"),
    ("mobile-banking-1.jpg", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800"),
    ("phone-woman-1.jpg", "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800"),
    ("tech-use-1.jpg", "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800"),
    ("mobile-app-1.jpg", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800"),
    ("phone-man-1.jpg", "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800"),
    ("digital-banking-1.jpg", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800"),
    ("tablet-use-1.jpg", "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800"),
    ("phone-payment-1.jpg", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800"),
    ("tech-professional-1.jpg", "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=800"),
    
    # Community/Team
    ("team-collaboration-1.jpg", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800"),
    ("group-friends-1.jpg", "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800"),
    ("community-1.jpg", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800"),
    ("team-meeting-1.jpg", "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800"),
    ("colleagues-1.jpg", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800"),
    ("group-discussion-1.jpg", "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800"),
    ("community-event-1.jpg", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800"),
    ("teamwork-1.jpg", "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800"),
    ("group-support-1.jpg", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800"),
    ("collaboration-1.jpg", "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800"),
    
    # Homes/Real Estate
    ("dream-home-1.jpg", "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800"),
    ("modern-home-1.jpg", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"),
    ("home-buyers-1.jpg", "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800"),
    ("house-family-1.jpg", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"),
    ("home-exterior-1.jpg", "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800"),
    ("new-home-1.jpg", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"),
    ("house-couple-1.jpg", "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800"),
    ("home-purchase-1.jpg", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"),
    ("real-estate-1.jpg", "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800"),
    ("home-ownership-1.jpg", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"),
    
    # Cards/Payments
    ("credit-card-1.jpg", "https://images.unsplash.com/photo-1556742393-d75f468bfcb0?w=800"),
    ("online-payment-1.jpg", "https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800"),
    ("card-transaction-1.jpg", "https://images.unsplash.com/photo-1556742393-d75f468bfcb0?w=800"),
    ("payment-device-1.jpg", "https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800"),
    ("card-use-1.jpg", "https://images.unsplash.com/photo-1556742393-d75f468bfcb0?w=800"),
    ("digital-payment-1.jpg", "https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800"),
    ("shopping-card-1.jpg", "https://images.unsplash.com/photo-1556742393-d75f468bfcb0?w=800"),
    ("payment-method-1.jpg", "https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800"),
    ("card-payment-1.jpg", "https://images.unsplash.com/photo-1556742393-d75f468bfcb0?w=800"),
    ("checkout-payment-1.jpg", "https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800"),
    
    # Savings/Investment
    ("savings-jar-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("investment-growth-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("money-growing-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("savings-goal-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("financial-growth-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("investment-plan-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("money-management-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("savings-strategy-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("wealth-building-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    ("financial-future-1.jpg", "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=800"),
    
    # Customer Service
    ("customer-support-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("service-agent-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("help-desk-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("support-team-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("call-center-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("customer-service-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("agent-help-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("support-agent-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("service-representative-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    ("help-center-1.jpg", "https://images.unsplash.com/photo-1556745757-8d76bdb6984b?w=800"),
    
    # Additional people variety
    ("woman-smiling-1.jpg", "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=800"),
    ("man-portrait-1.jpg", "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=800"),
    ("woman-professional-1.jpg", "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=800"),
    ("man-business-1.jpg", "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=800"),
    ("woman-casual-1.jpg", "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=800"),
    ("man-casual-1.jpg", "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800"),
    ("woman-smile-1.jpg", "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=800"),
    ("man-headshot-1.jpg", "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=800"),
    ("woman-executive-1.jpg", "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=800"),
    ("man-leader-1.jpg", "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=800"),
]

def download_image(url, save_path):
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

    print(f"Downloading {len(PEOPLE_IMAGES)} people images...")

    downloaded = []
    for i, (filename, url) in enumerate(PEOPLE_IMAGES):
        save_path = save_dir / filename

        if save_path.exists():
            print(f"  [{i+1}/{len(PEOPLE_IMAGES)}] Already exists: {filename}")
            downloaded.append(f"content/dam/people-images/{filename}")
            continue

        print(f"  [{i+1}/{len(PEOPLE_IMAGES)}] Downloading: {filename}")
        if download_image(url, save_path):
            downloaded.append(f"content/dam/people-images/{filename}")
            print(f"    Saved: {filename}")
        else:
            print(f"    Failed: {filename}")

    mapping = {
        'downloaded': downloaded,
        'count': len(downloaded)
    }

    with open('/home/taliban/websites/radisson-bank/backend/image_mapping.json', 'w') as f:
        json.dump(mapping, f, indent=2)

    print(f"\nDownloaded {len(downloaded)} images to {save_dir}")

if __name__ == '__main__':
    main()
