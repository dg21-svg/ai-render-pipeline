#!/usr/bin/env python3
"""Verify compliance metadata on all renders before publishing."""

import json
import os
import sys
from pathlib import Path

def check_compliance(renders_dir: str = "renders") -> bool:
    """Check all PNG renders have valid metadata. Returns True if all pass."""
    if not os.path.exists(renders_dir):
        print(f"[*] No renders directory found: {renders_dir}")
        return True

    pngs = sorted(Path(renders_dir).glob("*.png"))
    if not pngs:
        print(f"[*] No renders found in {renders_dir}")
        return True

    print(f"[*] Checking {len(pngs)} renders for compliance...\n")
    all_pass = True

    for png in pngs:
        metadata_file = str(png).replace('.png', '.metadata.json')

        if not os.path.exists(metadata_file):
            print(f"[✗] {png.name}: missing metadata")
            all_pass = False
            continue

        try:
            with open(metadata_file) as f:
                meta = json.load(f)

            # Validate required fields
            required = ["ai_generated", "disclosure", "prompt", "timestamp", "models", "output_path"]
            missing = [k for k in required if k not in meta]

            if missing:
                print(f"[✗] {png.name}: metadata missing fields {missing}")
                all_pass = False
            elif meta.get("ai_generated") is not True:
                print(f"[✗] {png.name}: ai_generated not set to true")
                all_pass = False
            else:
                print(f"[✓] {png.name}")
                print(f"    Disclosure: {meta['disclosure']}")
                print(f"    Prompt: {meta['prompt'][:60]}...")

        except json.JSONDecodeError as e:
            print(f"[✗] {png.name}: invalid JSON in metadata - {e}")
            all_pass = False

    print()
    if all_pass:
        print(f"[✓] All renders are compliant and safe to publish")
        return True
    else:
        print(f"[✗] Some renders have compliance issues. Fix before publishing.")
        return False

if __name__ == "__main__":
    success = check_compliance()
    sys.exit(0 if success else 1)
