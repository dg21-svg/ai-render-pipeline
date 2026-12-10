#!/usr/bin/env python3
"""
Example usage of fb_ads_manager library.
Run this to see what each workflow does (mocked data).
"""

# Mock the facebook_business module for demo purposes
class MockCampaign:
    def __init__(self, name, spend, roas, ctr):
        self.name = name
        self.spend = spend
        self.roas = roas
        self.ctr = ctr


def demo_audit():
    """Demo: Audit spend"""
    print("\n📊 AUDIT WORKFLOW - Find Wasted Spend")
    print("=" * 80)

    campaigns = [
        MockCampaign("Summer Sale Campaign", 2500, 2.1, 1.2),
        MockCampaign("Free Trial Offer", 1800, 1.8, 0.9),
        MockCampaign("Winter Promo", 1200, 1.3, 0.6),  # Underperformer
        MockCampaign("Newsletter Signup", 950, 0.9, 0.3),  # Major issue
        MockCampaign("Black Friday Prep", 3100, 2.5, 1.5),
    ]

    print(f"{'Campaign':<30} {'Spend':>10} {'ROAS':>8} {'CTR':>8} {'Status':>10}")
    print("-" * 80)

    wasting = []
    for c in campaigns:
        status = "🚨 BAD" if c.roas < 1.5 else "✓ OK"
        print(
            f"{c.name:<30} ${c.spend:>9.0f} {c.roas:>8.2f} {c.ctr:>7.2f}% {status:>10}"
        )
        if c.roas < 1.5:
            wasting.append(c)

    print("-" * 80)
    print(f"Total Spend: ${sum(c.spend for c in campaigns):,.0f}")
    print(f"Underperformers: {len(wasting)}")
    print("💡 Action: Pause bottom 2 campaigns, reallocate budget to top performer")


def demo_spy():
    """Demo: Spy on competitors"""
    print("\n🔍 SPY WORKFLOW - Analyze Competitors")
    print("=" * 80)

    competitor_ads = [
        ("Free Shipping Offer", 4200, "Lifestyle"),
        ("Expert Endorsement", 3800, "Social Proof"),
        ("Urgency: Limited Stock", 3200, "FOMO"),
        ("Money-Back Guarantee", 2900, "Risk Reversal"),
        ("Comparison vs Competition", 2100, "Differentiation"),
    ]

    print(f"{'Ad Theme':<30} {'Total Spend':>15} {'Angle':>20}")
    print("-" * 80)

    for theme, spend, angle in competitor_ads:
        print(f"{theme:<30} ${spend:>14,.0f} {angle:>20}")

    print("-" * 80)
    print("💡 Insights:")
    print("  • Lifestyle angle (Free Shipping) is their #1 spend")
    print("  • Social Proof (Expert Endorsement) resonates well")
    print("  • Time-limited offers (Urgency) convert higher")
    print("💡 Action: Test these angles in your next campaign")


def demo_signal():
    """Demo: Fix tracking"""
    print("\n🎯 SIGNAL WORKFLOW - Conversion Tracking Quality")
    print("=" * 80)

    print("Current Status:")
    print("  ✓ Pixel: Installed and firing")
    print("  ✗ Events: Only Purchase event configured (need 4+)")
    print("  ✗ Advanced Matching: Not enabled")
    print("  ✗ EMQ Score: 4.2/10 (target: 6.5+)")

    print("\nRecommendations:")
    print("  1. Add 4 more standard events: ViewContent, AddToCart, InitiateCheckout")
    print("  2. Upload customer lists with hashed emails/phones")
    print("  3. Implement server-side tracking (CAPI)")
    print("  4. Add user parameter hashing to pixel events")
    print("\n💡 Expected Impact: EMQ 4.2 → 6.8 (60% improvement in match quality)")


def demo_angles():
    """Demo: Setup angles"""
    print("\n🎨 ANGLES WORKFLOW - 15 Different Ad Angles")
    print("=" * 80)

    angles = [
        ("Busy Professionals", "Save 5 hours/week"),
        ("Budget Conscious", "50% less than competitors"),
        ("Feature Seekers", "Advanced analytics + automation"),
        ("Social Proof", "10,000+ customers love us"),
        ("Free Trial", "30-day free, no credit card"),
        ("ROI Focused", "Average ROI: 300% in 90 days"),
        ("Enterprise", "Dedicated support & custom setup"),
        ("Local Business", "Perfect for small teams"),
        ("Integration", "Works with all your favorite tools"),
        ("Security", "SOC 2 certified, enterprise-grade"),
    ]

    print(f"{'#':<3} {'Persona':<25} {'Messaging':<40}")
    print("-" * 80)

    for i, (persona, msg) in enumerate(angles, 1):
        print(f"{i:<3} {persona:<25} {msg:<40}")

    print(f"\n... and 5 more angles (Testimonial, Limited Time, Speed, Support, Educational)")
    print("=" * 80)
    print("💡 Strategy: Test all 15, scale top 3, pause bottom 5 weekly")


def demo_launch():
    """Demo: Launch campaign"""
    print("\n🚀 LAUNCH WORKFLOW - Deploy Campaign")
    print("=" * 80)

    print("Campaign Preview:")
    print("  Name: Q1 Growth Campaign")
    print("  Budget: $1,000/day")
    print("  Audience: 2.1M people")
    print("  Creatives: 1 video + 2 image variations")
    print("  Landing Page: /q1-offer")
    print("  Status: PAUSED (ready to review)")

    print("\nSetup Steps Completed:")
    print("  ✓ Campaign created")
    print("  ✓ Adset configured")
    print("  ✓ Ads assigned")
    print("  ✓ Targeting validated")

    print("\n💡 Next: Review and approve for launch")
    print("   Command: fb-ads launch --campaign-id ABC --start")


def demo_refresh():
    """Demo: Weekly refresh"""
    print("\n🔄 REFRESH WORKFLOW - Weekly Ad Rotation")
    print("=" * 80)

    print("Current Ad Performance:")
    print("  1. Video Ad #1 → CTR: 1.4% ✓ (Keep)")
    print("  2. Image Carousel → CTR: 1.1% ✓ (Keep)")
    print("  3. Static Image → CTR: 0.9% ⚠️ (Monitor)")
    print("  4. Text + Image → CTR: 0.6% 🚨 (Pause)")
    print("  5. Carousel v2 → CTR: 0.4% 🚨 (Pause)")

    print("\n📊 Refresh Plan:")
    print("  • Keep: Ads 1-2 (top 40%)")
    print("  • Monitor: Ad 3 (middle 20%)")
    print("  • Pause: Ads 4-5 (bottom 40%)")
    print("  • Create: 2 new creative variations")

    print("\n💡 Benefit: Prevents ad fatigue, maintains strong CTR")


def demo_rules():
    """Demo: Auto rules"""
    print("\n⚙️ RULES WORKFLOW - Automatic Optimization")
    print("=" * 80)

    print("Rules Configuration (Moderate Preset):")
    print("\nPause Ad If:")
    print("  • CPC > $3.00")
    print("  • CTR < 0.3%")
    print("  • ROAS < 1.5")

    print("\nScale Budget If:")
    print("  • ROAS > 2.0x")
    print("  • Budget increase: +15%")

    print("\nFrequency: Daily checks")
    print("Status: ✓ Enabled")

    print("\n💡 Automation: Runs 24/7, no manual intervention needed")


def demo_report():
    """Demo: Morning report"""
    print("\n📈 REPORT WORKFLOW - Morning Summary")
    print("=" * 80)

    print("Yesterday's Performance (12/9/2026):")
    print("  Total Spend: $4,850")
    print("  Impressions: 285,000")
    print("  Conversions: 42")
    print("  Overall ROAS: 1.8")

    print("\n🚀 Top Performers (Scale These):")
    print("  1. Summer Sale → ROAS: 2.5 ($2,100 spend)")
    print("  2. Black Friday Prep → ROAS: 2.3 ($1,800 spend)")
    print("  3. Newsletter → ROAS: 2.1 ($950 spend)")

    print("\n⚠️ Needs Attention (Pause or Refresh):")
    print("  1. Winter Promo → ROAS: 1.3 ($1,200 spend)")
    print("  2. Old Test → ROAS: 0.9 ($800 spend)")

    print("\n📋 Today's Action Items:")
    print("  1. Increase budget on top 3 performers (+20%)")
    print("  2. Pause Winter Promo campaign")
    print("  3. Launch 2 new test angles")
    print("  4. Check conversion tracking")


def main():
    """Run all demos."""
    print("\n" + "=" * 80)
    print("FB ADS MANAGER - 8 WORKFLOWS DEMO")
    print("=" * 80)

    demo_audit()
    demo_spy()
    demo_signal()
    demo_angles()
    demo_launch()
    demo_refresh()
    demo_rules()
    demo_report()

    print("\n" + "=" * 80)
    print("✅ All 8 workflows demonstrated")
    print("\nTo use with real data:")
    print("  1. pip install -r fb_ads_manager/requirements.txt")
    print("  2. python3 -m fb_ads_manager auth")
    print("  3. python3 -m fb_ads_manager report")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
