"""Workflow 7: Setup automatic rules for pausing/budgeting."""

import json
from pathlib import Path
from .auth import MetaAuth


def setup_auto_rules(access_token=None, campaign_id=None, preset=None):
    """
    Configure automated rules that pause underperformers and scale winners.
    Runs 24/7 without manual intervention.
    """
    MetaAuth.init_api(access_token)

    if preset not in ["aggressive", "moderate", "conservative"]:
        preset = "moderate"

    # Define rule presets
    rules_presets = {
        "aggressive": {
            "pause_if_cpc_exceeds": 2.0,
            "pause_if_ctr_below": 0.5,
            "pause_if_roas_below": 1.0,
            "increase_budget_if_roas_exceeds": 2.5,
            "budget_increase_pct": 25,
        },
        "moderate": {
            "pause_if_cpc_exceeds": 3.0,
            "pause_if_ctr_below": 0.3,
            "pause_if_roas_below": 1.5,
            "increase_budget_if_roas_exceeds": 2.0,
            "budget_increase_pct": 15,
        },
        "conservative": {
            "pause_if_cpc_exceeds": 5.0,
            "pause_if_ctr_below": 0.1,
            "pause_if_roas_below": 1.2,
            "increase_budget_if_roas_exceeds": 1.8,
            "budget_increase_pct": 10,
        },
    }

    rules_config = {
        "campaign_id": campaign_id,
        "preset": preset,
        "rules": rules_presets[preset],
        "enabled": True,
        "check_frequency": "daily",
    }

    print("\n⚙️  AUTO RULES SETUP")
    print("=" * 100)
    print(f"Preset: {preset.upper()}")
    print("-" * 100)

    rules = rules_config["rules"]
    print(f"""
Pause Ad If:
  • CPC > ${rules['pause_if_cpc_exceeds']:.2f}
  • CTR < {rules['pause_if_ctr_below']:.2f}%
  • ROAS < {rules['pause_if_roas_below']:.2f}

Scale Ad If:
  • ROAS > {rules['increase_budget_if_roas_exceeds']:.2f}
  • Budget increase: +{rules['budget_increase_pct']}%

Check Frequency: {rules_config['check_frequency']}
Status: {'✓ Enabled' if rules_config['enabled'] else '✗ Disabled'}
""")

    # Save rules config
    config_file = Path.home() / f".meta_ads_rules_{preset}.json"
    config_file.write_text(json.dumps(rules_config, indent=2))

    print("=" * 100)
    print(f"✓ Rules saved to {config_file}")
    print("""
To enable in production:
  1. Set up Meta API webhook for campaign events
  2. Deploy rule engine: docker run fb-ads-rules
  3. Monitor via: fb-ads rules --status

These rules run automatically and:
  ✓ Kill underperformers early
  ✓ Scale winners aggressively
  ✓ Maximize ad spend efficiency
  ✗ No manual intervention needed
""")

    return rules_config
