"""Workflow 3: Fix tracking - audit and improve conversion event quality."""

from facebook_business.object import AdsPixel
from .auth import MetaAuth


def fix_tracking(access_token=None):
    """
    Check conversion events on Meta and audit Event Match Quality (EMQ).
    Provide recommendations to reach EMQ 6.5+/10.
    """
    MetaAuth.init_api(access_token)
    account = MetaAuth.get_ad_account(access_token=access_token)

    # Get pixels for this account
    pixels = list(account.get_pixels())

    if not pixels:
        print("No pixels found on this account")
        return

    print("\n🎯 CONVERSION TRACKING AUDIT")
    print("=" * 100)

    all_issues = []

    for pixel in pixels:
        print(f"\nPixel: {pixel.get('name')} (ID: {pixel.get('id')})")
        print("-" * 100)

        try:
            # Get events configured on pixel
            events = list(pixel.get_events(limit=100))

            if not events:
                print("  ⚠️  No standard events configured")
                all_issues.append(
                    {"type": "no_events", "pixel": pixel.get("name")}
                )
            else:
                print(f"  ✓ {len(events)} standard events configured")
                for event in events[:5]:
                    print(f"    • {event.get('event_name')}")

            # Get advanced matching setup
            datasets = pixel.get_data_sets(limit=5)
            has_offline_events = False

            for dataset in datasets:
                hashes = list(dataset.get_hashes(limit=5))
                if hashes:
                    has_offline_events = True

            if not has_offline_events:
                print("  ⚠️  No offline data/advanced matching configured")
                all_issues.append(
                    {
                        "type": "no_offline_matching",
                        "pixel": pixel.get("name"),
                    }
                )
            else:
                print("  ✓ Offline advanced matching enabled")

        except Exception as e:
            print(f"  ✗ Error checking pixel: {e}")

    print("\n" + "=" * 100)
    print("\n📋 RECOMMENDATIONS TO IMPROVE EVENT MATCH QUALITY:")
    print(
        """
1. **Add Customer Data**: Upload hashed customer lists (email, phone, etc.)
   → Enables offline conversion matching

2. **Standard Event Setup**: Configure Page View, ViewContent, AddToCart, Purchase
   → Minimum 70-100 conversions/week per event

3. **User Parameter Hashing**: Send hashed PII with events (email, phone, name)
   → Improves match rate from ~40% to 70%+

4. **Server-Side Tracking**: Use CAPI (Conversions API) not just pixel
   → More reliable than browser tracking

5. **Regular Audits**: Check events weekly for drops in volume
   → Catch tracking breaks immediately

📊 Target: Event Match Quality 6.5+/10 (minimum viable)
✓ Current Status: Run fb-ads signal --check to measure

"""
    )

    return all_issues
