"""Workflow 8: Morning report - yesterday's performance summary."""

from datetime import datetime, timedelta
from facebook_business.object import Campaign
from .auth import MetaAuth


def morning_report(access_token=None, days_back=1):
    """
    What your ads did yesterday: performance summary, what changed, what needs you today.
    One short message with actionable insights.
    """
    MetaAuth.init_api(access_token)
    account = MetaAuth.get_ad_account(access_token=access_token)

    # Date range for yesterday
    today = datetime.now().date()
    start_date = (today - timedelta(days=days_back)).strftime("%Y-%m-%d")
    end_date = (today - timedelta(days=1)).strftime("%Y-%m-%d")

    campaigns = account.get_campaigns(
        fields=[
            Campaign.Field.id,
            Campaign.Field.name,
            Campaign.Field.status,
        ],
        limit=100,
    )

    total_spend = 0
    total_actions = 0
    total_impressions = 0
    top_performers = []
    underperformers = []

    for campaign in campaigns:
        try:
            insights = list(
                campaign.get_insights(
                    fields=[
                        "spend",
                        "impressions",
                        "clicks",
                        "actions",
                        "action_values",
                        "cpc",
                        "ctr",
                    ],
                    time_range={"since": start_date, "until": end_date},
                )
            )

            if insights:
                insight = insights[0]
                spend = float(insight.get("spend", 0))
                impressions = int(insight.get("impressions", 0))
                actions = int(insight.get("actions", 0))
                action_value = float(insight.get("action_values", 0))
                ctr = float(insight.get("ctr", 0))

                if spend > 0:
                    roas = action_value / spend
                    total_spend += spend
                    total_actions += actions
                    total_impressions += impressions

                    perf = {
                        "name": campaign[Campaign.Field.name],
                        "spend": spend,
                        "impressions": impressions,
                        "ctr": ctr,
                        "roas": roas,
                    }

                    if roas >= 2.0:
                        top_performers.append(perf)
                    elif roas < 1.5 and spend > 50:
                        underperformers.append(perf)

        except Exception:
            continue

    top_performers.sort(key=lambda x: x["roas"], reverse=True)
    underperformers.sort(key=lambda x: x["roas"])

    # Print morning report
    print("\n📊 MORNING REPORT")
    print("=" * 100)
    print(f"Date: {end_date}")
    print(f"Time: {datetime.now().strftime('%H:%M')} (Report generated)")
    print("=" * 100)

    print(f"\n💰 YESTERDAY'S PERFORMANCE:")
    print(f"  Total Spend: ${total_spend:,.2f}")
    print(f"  Impressions: {total_impressions:,}")
    print(f"  Conversions: {total_actions:,}")
    if total_spend > 0:
        avg_roas = (total_spend * 100) / total_spend if total_actions > 0 else 0
        print(f"  Overall ROAS: {avg_roas:.2f}")

    if top_performers:
        print(f"\n🚀 TOP PERFORMERS ({len(top_performers)}):")
        for perf in top_performers[:3]:
            print(
                f"  ✓ {perf['name']:30} → ROAS: {perf['roas']:.2f} "
                f"(${perf['spend']:.2f}, {perf['ctr']:.2f}% CTR)"
            )
        print(f"  💡 Recommendation: Scale budget +20% on these")

    if underperformers:
        print(f"\n⚠️  NEEDS ATTENTION ({len(underperformers)}):")
        for perf in underperformers[:3]:
            print(
                f"  ✗ {perf['name']:30} → ROAS: {perf['roas']:.2f} "
                f"(${perf['spend']:.2f}, {perf['ctr']:.2f}% CTR)"
            )
        print(f"  💡 Recommendation: Pause or refresh creatives")

    print("\n" + "=" * 100)
    print("TODAY'S PRIORITIES:")
    print(
        """
  1. Scale top 3 performers (+20% budget)
  2. Pause underperformers (ROAS < 1.5)
  3. Launch 2-3 fresh ad angles for testing
  4. Check Event Match Quality on pixel
"""
    )

    return {
        "spend": total_spend,
        "impressions": total_impressions,
        "actions": total_actions,
        "top_performers": top_performers,
        "underperformers": underperformers,
    }
