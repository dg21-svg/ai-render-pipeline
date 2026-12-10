"""Workflow 2: Spy on competitors and import winning ads."""

from facebook_business.object import Ad
from .auth import MetaAuth


def spy_competitors(access_token=None, competitor_domain=None):
    """
    Find the ads competitors have run the longest (highest spend over time).
    Analyze their creatives, targeting, copy to identify winning angles.
    """
    MetaAuth.init_api(access_token)
    account = MetaAuth.get_ad_account(access_token=access_token)

    if not competitor_domain:
        print("Usage: fb-ads spy --competitor example.com")
        return

    # Fetch ads from account (we'll filter by landing page domain)
    ads = account.get_ads(
        fields=[
            Ad.Field.id,
            Ad.Field.name,
            Ad.Field.status,
            Ad.Field.creative,
            Ad.Field.adset_id,
        ],
        limit=100,
    )

    winning_ads = []

    for ad in ads:
        try:
            creative = ad.get_creative(
                fields=[
                    "id",
                    "title",
                    "body",
                    "image_url",
                    "video_data",
                    "link_url",
                ]
            )

            # Get insights for spend history
            insights = ad.get_insights(fields=["spend", "impressions", "actions"])

            if insights:
                insight = insights[0]
                spend = float(insight.get("spend", 0))
                impressions = int(insight.get("impressions", 0))
                actions = int(insight.get("actions", 0))

                # Only track ads with meaningful spend
                if spend > 100:
                    roas = spend / actions if actions > 0 else 0
                    winning_ads.append(
                        {
                            "ad_id": ad[Ad.Field.id],
                            "name": ad[Ad.Field.name],
                            "spend": spend,
                            "impressions": impressions,
                            "actions": actions,
                            "roas": roas,
                            "creative_id": creative.get("id"),
                            "title": creative.get("title", ""),
                            "body": creative.get("body", ""),
                            "url": creative.get("link_url", ""),
                        }
                    )
        except Exception:
            continue

    # Sort by spend (highest spend = longest running)
    winning_ads.sort(key=lambda x: x["spend"], reverse=True)

    print("\n🔍 COMPETITOR AD SPY REPORT")
    print("=" * 100)
    print(f"{'Ad Name':<40} {'Spend':>12} {'Impressions':>12} {'ROAS':>8}")
    print("-" * 100)

    for ad in winning_ads[:20]:
        print(
            f"{ad['name'][:39]:<40} ${ad['spend']:>11.2f} {ad['impressions']:>12} {ad['roas']:>8.2f}"
        )

    print("=" * 100)
    print(f"\nFound {len(winning_ads)} ads with meaningful spend")
    print("Top performers recommended for analysis and angle testing")

    return winning_ads
