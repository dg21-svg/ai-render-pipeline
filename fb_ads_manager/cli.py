"""CLI interface for fb_ads_manager."""

import click
from . import (
    audit_spend,
    spy_competitors,
    fix_tracking,
    setup_angles,
    launch_campaign,
    refresh_weekly,
    setup_auto_rules,
    morning_report,
)
from .auth import MetaAuth


@click.group()
def cli():
    """Facebook/Instagram Ads Manager - Automate your ad operations."""
    pass


@cli.command()
@click.option("--token", prompt="Meta Access Token", hide_input=True)
@click.option("--account", prompt="Ad Account ID (ACT_XXXXX)")
def auth(token, account):
    """Setup Meta API credentials."""
    MetaAuth.save_credentials(token, account)


@cli.command()
@click.option("--limit", default=100, help="Max campaigns to audit")
def audit(limit):
    """Find wasted spend across campaigns."""
    audit_spend(limit=limit)


@cli.command()
@click.option("--competitor", prompt="Competitor domain")
def spy(competitor):
    """Spy on competitor ads."""
    spy_competitors(competitor_domain=competitor)


@cli.command()
def signal():
    """Audit conversion tracking and Event Match Quality."""
    fix_tracking()


@cli.command()
def angles():
    """Setup 10-15 ad angles with different messaging."""
    setup_angles()


@cli.command()
@click.option("--campaign", required=True, help="Campaign name")
@click.option("--budget", type=float, required=True, help="Daily budget")
@click.option("--audience", required=True, help="Audience ID")
@click.option("--creative", required=True, help="Creative ID")
def launch(campaign, budget, audience, creative):
    """Launch a new campaign."""
    launch_campaign(
        campaign_name=campaign,
        budget=budget,
        audience_id=audience,
        creative_id=creative,
    )


@cli.command()
@click.option("--adset", required=True, help="Adset ID")
def refresh(adset):
    """Weekly refresh - rotate bottom 20% of ads."""
    refresh_weekly(adset_id=adset)


@cli.command()
@click.option("--preset", default="moderate", type=click.Choice(["aggressive", "moderate", "conservative"]))
@click.option("--campaign", help="Campaign ID")
def rules(preset, campaign):
    """Setup automatic pausing and scaling rules."""
    setup_auto_rules(campaign_id=campaign, preset=preset)


@cli.command()
@click.option("--days", default=1, help="Days back to report")
def report(days):
    """Get morning report - yesterday's performance."""
    morning_report(days_back=days)


if __name__ == "__main__":
    cli()
