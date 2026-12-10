"""Meta API authentication and client initialization."""

import os
import json
from pathlib import Path
from facebook_business.api import FacebookAdsApi
from facebook_business.session import Session


class MetaAuth:
    """Handle Meta/Facebook ads API authentication."""

    CONFIG_FILE = Path.home() / ".meta_ads_config.json"

    @staticmethod
    def save_credentials(access_token: str, ad_account_id: str = None):
        """Save Meta credentials locally."""
        config = {
            "access_token": access_token,
            "ad_account_id": ad_account_id or "",
        }
        MetaAuth.CONFIG_FILE.write_text(json.dumps(config, indent=2))
        print(f"✓ Credentials saved to {MetaAuth.CONFIG_FILE}")

    @staticmethod
    def load_credentials():
        """Load saved Meta credentials."""
        if not MetaAuth.CONFIG_FILE.exists():
            return None, None

        config = json.loads(MetaAuth.CONFIG_FILE.read_text())
        return config.get("access_token"), config.get("ad_account_id")

    @staticmethod
    def init_api(access_token: str = None):
        """Initialize Facebook Ads API."""
        if not access_token:
            access_token, _ = MetaAuth.load_credentials()

        if not access_token:
            raise ValueError(
                "No access token. Set via: fb-ads auth --token YOUR_TOKEN"
            )

        FacebookAdsApi.init(access_token=access_token)
        return access_token

    @staticmethod
    def get_ad_account(ad_account_id: str = None, access_token: str = None):
        """Get AdAccount object."""
        if not access_token:
            access_token = MetaAuth.init_api()

        if not ad_account_id:
            _, ad_account_id = MetaAuth.load_credentials()

        if not ad_account_id:
            raise ValueError(
                "No ad account ID. Set via: fb-ads auth --account ACT_XXXXX"
            )

        from facebook_business.object import AdAccount

        return AdAccount(ad_account_id)
