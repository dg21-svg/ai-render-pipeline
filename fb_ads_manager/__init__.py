"""Facebook/Instagram ads management system."""

__version__ = "0.1.0"

from .auth import MetaAuth
from .audit import audit_spend
from .spy import spy_competitors
from .signal import fix_tracking
from .angles import setup_angles
from .launch import launch_campaign
from .refresh import refresh_weekly
from .rules import setup_auto_rules
from .report import morning_report

__all__ = [
    "MetaAuth",
    "audit_spend",
    "spy_competitors",
    "fix_tracking",
    "setup_angles",
    "launch_campaign",
    "refresh_weekly",
    "setup_auto_rules",
    "morning_report",
]
