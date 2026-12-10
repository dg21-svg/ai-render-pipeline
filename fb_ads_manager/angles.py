"""Workflow 4: Setup 10-15 different ad angles with variations."""

import json
from pathlib import Path
from .auth import MetaAuth


def setup_angles(access_token=None, campaign_id=None, angles_config=None):
    """
    Create 10-15 ads, each targeting a different persona/angle.
    Each angle gets its own landing page variant with matching messaging.
    """
    if not angles_config:
        angles_config = {
            "angles": [
                {
                    "name": "Busy Professionals",
                    "messaging": "Save 5 hours/week",
                    "cta": "Get Started Free",
                },
                {
                    "name": "Budget Conscious",
                    "messaging": "50% less than competitors",
                    "cta": "Compare Pricing",
                },
                {
                    "name": "Feature Seekers",
                    "messaging": "Advanced analytics + automation",
                    "cta": "See Features",
                },
                {
                    "name": "Social Proof",
                    "messaging": "10,000+ customers love us",
                    "cta": "Read Reviews",
                },
                {
                    "name": "Free Trial",
                    "messaging": "30-day free trial, no credit card",
                    "cta": "Start Trial",
                },
                {
                    "name": "ROI Focused",
                    "messaging": "Average ROI: 300% in 90 days",
                    "cta": "Calculate ROI",
                },
                {
                    "name": "Enterprise",
                    "messaging": "Dedicated support & custom setup",
                    "cta": "Talk to Sales",
                },
                {
                    "name": "Local Business",
                    "messaging": "Perfect for small teams",
                    "cta": "Learn More",
                },
                {
                    "name": "Integration",
                    "messaging": "Works with all your favorite tools",
                    "cta": "See Integrations",
                },
                {
                    "name": "Security",
                    "messaging": "SOC 2 certified, enterprise-grade",
                    "cta": "Security Details",
                },
                {
                    "name": "Speed",
                    "messaging": "Setup in 5 minutes",
                    "cta": "Quick Setup",
                },
                {
                    "name": "Support",
                    "messaging": "24/7 customer support included",
                    "cta": "Contact Support",
                },
                {
                    "name": "Educational",
                    "messaging": "Learn best practices from experts",
                    "cta": "Watch Webinars",
                },
                {
                    "name": "Limited Time",
                    "messaging": "Early bird special: 40% off",
                    "cta": "Claim Offer",
                },
                {
                    "name": "Testimonial",
                    "messaging": '"Best decision we made" - CEO, TechCorp',
                    "cta": "See Case Study",
                },
            ]
        }

    MetaAuth.init_api(access_token)

    print("\n🎨 AD ANGLES SETUP")
    print("=" * 100)
    print(f"Total Angles: {len(angles_config['angles'])}")
    print("-" * 100)

    for i, angle in enumerate(angles_config["angles"], 1):
        print(
            f"{i:2}. {angle['name']:25} → {angle['messaging'][:40]:40} [{angle['cta']}]"
        )

    # Save config for later use
    config_file = Path.home() / ".meta_ads_angles.json"
    config_file.write_text(json.dumps(angles_config, indent=2))

    print("\n" + "=" * 100)
    print(f"✓ Angles saved to {config_file}")
    print("""
Next steps:
1. Create landing page variants with matching messaging per angle
2. Run: fb-ads launch --campaign-id ABC --use-angles
3. Monitor performance by angle, scale winners
""")

    return angles_config
