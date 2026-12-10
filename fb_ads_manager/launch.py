"""Workflow 5: Launch campaigns with full setup."""

from facebook_business.object import Campaign, AdSet, Ad
from .auth import MetaAuth


def launch_campaign(
    access_token=None,
    campaign_name=None,
    budget=None,
    audience_id=None,
    creative_id=None,
    placement="all",
):
    """
    Build and launch a full campaign with adset and ads.
    Shows plan and waits for confirmation before switching on.
    """
    if not all([campaign_name, budget, audience_id, creative_id]):
        print(
            "Usage: fb-ads launch --campaign 'Name' --budget 1000 --audience AUD_ID --creative CRE_ID"
        )
        return

    MetaAuth.init_api(access_token)
    account = MetaAuth.get_ad_account(access_token=access_token)

    print("\n🚀 CAMPAIGN LAUNCH PLAN")
    print("=" * 100)
    print(f"Campaign Name: {campaign_name}")
    print(f"Daily Budget: ${budget}")
    print(f"Audience: {audience_id}")
    print(f"Creative: {creative_id}")
    print(f"Placement: {placement}")
    print("=" * 100)

    print("\n📋 SETUP STEPS:")
    print("1. Create campaign (objective: CONVERSIONS)")
    print("2. Create adset with targeting")
    print("3. Create ad with creative")
    print("4. Status: PAUSED (review before launch)")
    print("\n" + "=" * 100)

    try:
        # Create campaign
        campaign = account.create_campaign(
            {
                Campaign.Field.name: campaign_name,
                Campaign.Field.objective: "CONVERSIONS",
                Campaign.Field.status: Campaign.Status.paused,
            }
        )
        print(f"✓ Campaign created: {campaign[Campaign.Field.id]}")

        # Create adset
        adset = campaign.create_ad_set(
            {
                AdSet.Field.name: f"{campaign_name} - Adset",
                AdSet.Field.daily_budget: int(float(budget) * 100),  # In cents
                AdSet.Field.targeting: {
                    "custom_audiences": [audience_id],
                },
                AdSet.Field.optimization_goal: "CONVERSIONS",
                AdSet.Field.status: AdSet.Status.paused,
            }
        )
        print(f"✓ Adset created: {adset[AdSet.Field.id]}")

        # Create ad
        ad = adset.create_ad(
            {
                Ad.Field.name: f"{campaign_name} - Ad",
                Ad.Field.creative_id: creative_id,
                Ad.Field.status: Ad.Status.paused,
            }
        )
        print(f"✓ Ad created: {ad[Ad.Field.id]}")

        print("\n" + "=" * 100)
        print("✅ Campaign ready to launch (paused)")
        print(f"\nTo go live: fb-ads launch --campaign-id {campaign[Campaign.Field.id]} --start")

        return {
            "campaign_id": campaign[Campaign.Field.id],
            "adset_id": adset[AdSet.Field.id],
            "ad_id": ad[Ad.Field.id],
        }

    except Exception as e:
        print(f"✗ Error launching campaign: {e}")
        return None
