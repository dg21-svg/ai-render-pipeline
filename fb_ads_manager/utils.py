"""Utility functions for fb_ads_manager."""

from datetime import datetime, timedelta


def date_range(days_back=1):
    """Get start and end dates for a given number of days back."""
    today = datetime.now().date()
    end_date = today - timedelta(days=1)
    start_date = end_date - timedelta(days=days_back - 1)
    return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")


def format_currency(amount):
    """Format amount as currency string."""
    return f"${amount:,.2f}"


def format_percentage(value):
    """Format value as percentage."""
    return f"{value:.2f}%"


def parse_account_id(account_id):
    """Parse and validate Meta account ID format."""
    if not account_id:
        raise ValueError("Account ID cannot be empty")

    # Add ACT_ prefix if missing
    if not account_id.startswith("ACT_"):
        account_id = f"ACT_{account_id}"

    return account_id


def evaluate_performance(roas, threshold_good=2.0, threshold_bad=1.5):
    """Return performance level based on ROAS."""
    if roas >= threshold_good:
        return "great"
    elif roas >= threshold_bad:
        return "ok"
    else:
        return "bad"
