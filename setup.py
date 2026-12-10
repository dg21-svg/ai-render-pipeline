"""Setup script for fb_ads_manager."""

from setuptools import setup, find_packages

setup(
    name="fb-ads-manager",
    version="0.1.0",
    description="Automate Facebook/Instagram ad operations",
    packages=find_packages(),
    install_requires=[
        "facebook-business>=20.0.0",
        "click>=8.1.0",
    ],
    entry_points={
        "console_scripts": [
            "fb-ads=fb_ads_manager.cli:cli",
        ],
    },
    python_requires=">=3.8",
)
