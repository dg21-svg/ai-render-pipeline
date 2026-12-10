"""Workflow 1: Audit spend across all campaigns."""

from facebook_business.object import Campaign
from .auth import MetaAuth


def audit_spend(access_token=None, limit=None):
    """
    Find wasted spend: analyze ROAS, CPR, and performance across all campaigns.
    Shows which campaigns are bleeding money.
    """
    MetaAuth.init_api(access_token)
    account = MetaAuth.get_ad_account(access_token=access_token)

    campaigns = account.get_campaigns(
        fields=[
            Campaign.Field.id,
            Campaign.Field.name,
            Campaign.Field.status,
            Campaign.Field.daily_budget,
            Campaign.Field.lifetime_budget,
        ],
        limit=limit,
    )

    results = []
    for campaign in campaigns:
        insights = campaign.get_insights(
            fields=[
                "spend",
                "impressions",
                "clicks",
                "actions",
                "action_values",
                "cpc",
                "cpm",
                "ctr",
            ]
        )

        if insights:
            insight = insights[0]
            spend = float(insight.get("spend", 0))
            impressions = int(insight.get("impressions", 0))
            clicks = int(insight.get("clicks", 0))
            actions = int(insight.get("actions", 0))
            action_value = float(insight.get("action_values", 0))

            # Calculate efficiency metrics
            roas = action_value / spend if spend > 0 else 0
            cpr = spend / actions if actions > 0 else float("inf")
            ctr = (clicks / impressions * 100) if impressions > 0 else 0

            # Flag underperformers (ROAS < 1.5 or high CPR)
            is_wasting = roas < 1.5 or cpr > 50

            results.append(
                {
                    "id": campaign[Campaign.Field.id],
                    "name": campaign[Campaign.Field.name],
                    "status": campaign[Campaign.Field.status],
                    "spend": spend,
                    "impressions": impressions,
                    "clicks": clicks,
                    "actions": actions,
                    "roas": round(roas, 2),
                    "cpr": round(cpr, 2),
                    "ctr": round(ctr, 2),
                    "wasting_money": is_wasting,
                }
            )

    # Sort by spend descending to show biggest waste first
    results.sort(key=lambda x: x["spend"], reverse=True)

    # Print report
    print("\n📊 CAMPAIGN SPEND AUDIT")
    print("=" * 100)
    print(
        f"{'Campaign':<40} {'Spend':>10} {'ROAS':>8} {'CPR':>8} {'CTR':>8} {'Status':>12}"
    )
    print("-" * 100)

    wasting = []
    for r in results:
        marker = "🚨" if r["wasting_money"] else "✓"
        print(
            f"{marker} {r['name'][:39]:<38} ${r['spend']:>9.2f} "
            f"{r['roas']:>8} ${r['cpr']:>7.2f} {r['ctr']:>7.2f}% {r['status']:>12}"
        )
        if r["wasting_money"]:
            wasting.append(r)

    print("=" * 100)
    print(f"\n💰 Total Campaigns: {len(results)}")
    print(f"🚨 Wasting Money: {len(wasting)}")

    if wasting:
        print("\n⚠️  Top Waste Candidates (Recommended Actions):")
        for w in wasting[:5]:
            print(f"  • {w['name']}: ROAS={w['roas']}, CPR=${w['cpr']:.2f}")

    return results
