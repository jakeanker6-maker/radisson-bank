#!/usr/bin/env python3
"""Generate SVG people placeholder images."""
import json
from pathlib import Path


PEOPLE_SVGS = [
    # Business/Professional
    ("business-person-1.svg", "#4A90D9", "Business Professional"),
    ("business-woman-1.svg", "#7B68EE", "Business Woman"),
    ("professional-man-1.svg", "#2E8B57", "Professional"),
    ("business-woman-2.svg", "#DB7093", "Executive"),
    ("professional-man-2.svg", "#20B2AA", "Advisor"),
    ("business-team-1.svg", "#4682B4", "Team"),
    ("business-meeting-1.svg", "#6A5ACD", "Meeting"),
    ("office-worker-1.svg", "#5F9EA0", "Office"),
    ("business-woman-3.svg", "#9370DB", "Manager"),
    ("professional-man-3.svg", "#3CB371", "Director"),
    
    # Families/Customers
    ("family-1.svg", "#FF6347", "Family"),
    ("couple-1.svg", "#FF7F50", "Couple"),
    ("family-home-1.svg", "#CD5C5C", "Homeowners"),
    ("family-2.svg", "#E9967A", "Family"),
    ("couple-2.svg", "#F08080", "Partners"),
    ("family-3.svg", "#FA8072", "Family"),
    ("parents-kids-1.svg", "#FFA07A", "Parents"),
    ("family-dinner-1.svg", "#FFB6C1", "Family"),
    ("couple-home-1.svg", "#FFC0CB", "Couple"),
    ("family-walking-1.svg", "#FFDAB9", "Family"),
    
    # Financial/Banking
    ("financial-advisor-1.svg", "#4169E1", "Advisor"),
    ("financial-planning-1.svg", "#6495ED", "Planning"),
    ("laptop-work-1.svg", "#00CED1", "Digital"),
    ("consultation-1.svg", "#48D1CC", "Consultation"),
    ("advisor-meeting-1.svg", "#40E0D0", "Advisor"),
    ("business-analytics-1.svg", "#00FA9A", "Analytics"),
    ("financial-report-1.svg", "#7FFFD4", "Finance"),
    ("calculator-finance-1.svg", "#66CDAA", "Calculator"),
    ("investment-meeting-1.svg", "#8FBC8F", "Investment"),
    ("banking-advisor-1.svg", "#90EE90", "Banking"),
    
    # Mobile/Tech
    ("phone-use-1.svg", "#FF69B4", "Mobile"),
    ("mobile-banking-1.svg", "#FF1493", "Banking"),
    ("phone-woman-1.svg", "#C71585", "Phone"),
    ("tech-use-1.svg", "#DB7093", "Technology"),
    ("mobile-app-1.svg", "#FF00FF", "App"),
    ("phone-man-1.svg", "#EE82EE", "Phone"),
    ("digital-banking-1.svg", "#DDA0DD", "Digital"),
    ("tablet-use-1.svg", "#BA55D3", "Tablet"),
    ("phone-payment-1.svg", "#9370DB", "Payment"),
    ("tech-professional-1.svg", "#8A2BE2", "Tech"),
    
    # Community/Team
    ("team-collaboration-1.svg", "#FF8C00", "Team"),
    ("group-friends-1.svg", "#FFA500", "Group"),
    ("community-1.svg", "#FFD700", "Community"),
    ("team-meeting-1.svg", "#FFDAB9", "Meeting"),
    ("colleagues-1.svg", "#FFE4B5", "Colleagues"),
    ("group-discussion-1.svg", "#FFEBCD", "Discussion"),
    ("community-event-1.svg", "#FFE4C4", "Event"),
    ("teamwork-1.svg", "#FFDEAD", "Teamwork"),
    ("group-support-1.svg", "#F5DEB3", "Support"),
    ("collaboration-1.svg", "#DEB887", "Collaboration"),
    
    # Homes/Real Estate
    ("dream-home-1.svg", "#8B4513", "Home"),
    ("modern-home-1.svg", "#A0522D", "Home"),
    ("home-buyers-1.svg", "#CD853F", "Buyers"),
    ("house-family-1.svg", "#D2691E", "Family"),
    ("home-exterior-1.svg", "#B8860B", "Home"),
    ("new-home-1.svg", "#DAA520", "New Home"),
    ("house-couple-1.svg", "#BC8F8F", "Couple"),
    ("home-purchase-1.svg", "#C4A484", "Purchase"),
    ("real-estate-1.svg", "#A52A2A", "Real Estate"),
    ("home-ownership-1.svg", "#8B0000", "Ownership"),
    
    # Cards/Payments
    ("credit-card-1.svg", "#2F4F4F", "Card"),
    ("online-payment-1.svg", "#008080", "Payment"),
    ("card-transaction-1.svg", "#20B2AA", "Transaction"),
    ("payment-device-1.svg", "#5F9EA0", "Device"),
    ("card-use-1.svg", "#66CDAA", "Card"),
    ("digital-payment-1.svg", "#7FFFD4", "Digital"),
    ("shopping-card-1.svg", "#40E0D0", "Shopping"),
    ("payment-method-1.svg", "#00CED1", "Method"),
    ("card-payment-1.svg", "#48D1CC", "Payment"),
    ("checkout-payment-1.svg", "#00FFFF", "Checkout"),
    
    # Savings/Investment
    ("savings-jar-1.svg", "#006400", "Savings"),
    ("investment-growth-1.svg", "#228B22", "Growth"),
    ("money-growing-1.svg", "#32CD32", "Money"),
    ("savings-goal-1.svg", "#90EE90", "Goal"),
    ("financial-growth-1.svg", "#98FB98", "Finance"),
    ("investment-plan-1.svg", "#8FBC8F", "Plan"),
    ("money-management-1.svg", "#3CB371", "Management"),
    ("savings-strategy-1.svg", "#2E8B57", "Strategy"),
    ("wealth-building-1.svg", "#228B22", "Wealth"),
    ("financial-future-1.svg", "#006400", "Future"),
    
    # Customer Service
    ("customer-support-1.svg", "#191970", "Support"),
    ("service-agent-1.svg", "#000080", "Agent"),
    ("help-desk-1.svg", "#0000CD", "Help"),
    ("support-team-1.svg", "#4169E1", "Team"),
    ("call-center-1.svg", "#1E90FF", "Call"),
    ("customer-service-1.svg", "#6495ED", "Service"),
    ("agent-help-1.svg", "#87CEEB", "Agent"),
    ("support-agent-1.svg", "#00BFFF", "Support"),
    ("service-representative-1.svg", "#ADD8E6", "Service"),
    ("help-center-1.svg", "#B0C4DE", "Help"),
    
    # Additional people
    ("woman-smiling-1.svg", "#C71585", "Smile"),
    ("man-portrait-1.svg", "#4682B4", "Portrait"),
    ("woman-professional-1.svg", "#DB7093", "Professional"),
    ("man-business-1.svg", "#5F9EA0", "Business"),
    ("woman-casual-1.svg", "#FF69B4", "Casual"),
    ("man-casual-1.svg", "#20B2AA", "Casual"),
    ("woman-smile-1.svg", "#FF1493", "Smile"),
    ("man-headshot-1.svg", "#48D1CC", "Headshot"),
    ("woman-executive-1.svg", "#DDA0DD", "Executive"),
    ("man-leader-1.svg", "#BA55D3", "Leader"),
]

SVG_TEMPLATE = '''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
  <rect width="800" height="600" fill="{color}" opacity="0.15"/>
  <circle cx="400" cy="220" r="80" fill="{color}" opacity="0.6"/>
  <ellipse cx="400" cy="420" rx="120" ry="80" fill="{color}" opacity="0.6"/>
  <text x="400" y="560" font-family="Arial, sans-serif" font-size="24" fill="{color}" text-anchor="middle" opacity="0.8">{label}</text>
</svg>'''

def main():
    base_dir = Path('/home/taliban/websites/radisson-bank/www.truist.com')
    save_dir = base_dir / 'content/dam/people-images'
    save_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating {len(PEOPLE_SVGS)} SVG people placeholders...")

    generated = []
    for filename, color, label in PEOPLE_SVGS:
        save_path = save_dir / filename
        svg_content = SVG_TEMPLATE.format(color=color, label=label)
        
        with open(save_path, 'w') as f:
            f.write(svg_content)
        
        generated.append(f"content/dam/people-images/{filename}")
        print(f"  Generated: {filename}")

    mapping = {
        'downloaded': generated,
        'count': len(generated)
    }

    with open('/home/taliban/websites/radisson-bank/backend/image_mapping.json', 'w') as f:
        json.dump(mapping, f, indent=2)

    print(f"\nGenerated {len(generated)} SVG placeholders in {save_dir}")

if __name__ == '__main__':
    main()
