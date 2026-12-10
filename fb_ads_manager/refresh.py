"""Workflow 6: Weekly refresh - rotate bottom 20% of ads."""

from facebook_business.object import Ad, AdSet
from .auth import MetaAuth


def refresh_weekly(access_token=None, adset_id=None):
    """
    Analyze ad performance, pause bottom 20%, create fresh variants.
    Keeps ads fresh to prevent fatigue and maintain CTR.
    """
    MetaAuth.init_api(access_token)
    account = MetaAuth.get_ad_account(access_token=access_token)

    if not adset_id:
        print("Usage: fb-ads refresh --adset-id ADS_123")
        return

    adset = AdSet(adset_id)

    # Get all ads in adset
    ads = list(
        adset.get_ads(
            fields=[
                Ad.Field.id,
                Ad.Field.name,
                Ad.Field.status,
            ]
        )
    )

    print("\n🔄 WEEKLY AD REFRESH")
    print("=" * 100)
    print(f"Adset: {adset_id}")
    print(f"Active Ads: {len(ads)}")
    print("-" * 100)

    # Get insights for each ad
    ad_perf = []
    for ad in ads:
        try:
            insights = list(ad.get_insights(fields=["spend", "ctr", "cpc"]))
            if insights:
                insight = insights[0]
                ctr = float(insight.get("ctr", 0))
                cpc = float(insight.get("cpc", 0))
                spend = float(insight.get("spend", 0))

                ad_perf.append(
                    {
                        "id": ad[Ad.Field.id],
                        "name": ad[Ad.Field.name],
                        "ctr": ctr,
                        "cpc": cpc,
                        "spend": spend,
                        "status": ad[Ad.Field.status],
                    }
                )
        except Exception:
            continue

    # Sort by CTR (best to worst)
    ad_perf.sort(key=lambda x: x["ctr"], reverse=True)

    print("Current Performance:")
    for i, perf in enumerate(ad_perf, 1):
        print(
            f"  {i}. {perf['name'][:30]:30} → CTR: {perf['ctr']:.2f}% CPC: ${perf['cpc']:.2f}"
        )

    # Identify bottom 20%
    bottom_count = max(1, len(ad_perf) // 5)
    bottom_ads = ad_perf[-bottom_count:]

    print(f"\n📊 Refresh Plan:")
    print(f"  • Keep Top 80% ({len(ad_perf) - bottom_count} ads)")
    print(f"  • Pause Bottom 20% ({bottom_count} ads)")
    print(f"  • Create new variants for refresh")

    if bottom_ads:
        print("\n🚨 Ads to Pause (Lowest CTR):")
        for ad in bottom_ads:
            print(f"  • {ad['name']} (CTR: {ad['ctr']:.2f}%)")

    print("\n" + "=" * 100)
    print("💡 Recommendation: Create 2-3 fresh creatives to replace pausers")
    print("   This prevents ad fatigue and maintains strong CTR")

    return {
        "total_ads": len(ad_perf),
        "to_pause": bottom_ads,
        "to_refresh": bottom_count,
    }
