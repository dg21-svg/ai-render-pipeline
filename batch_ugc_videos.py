#!/usr/bin/env python3
"""Batch generate UGC videos from a CSV or JSON list of products."""

import json
import sys
from pathlib import Path
from generate_ugc_video import generate_copy, render_video

def batch_from_json(json_file: str):
    """Generate videos from JSON file: [{"brief": "...", "name": "..."}, ...]"""
    data = json.loads(Path(json_file).read_text())
    for i, item in enumerate(data, 1):
        brief = item["brief"]
        name = item.get("name", f"product_{i}")
        print(f"\n[{i}/{len(data)}] {name}")
        try:
            copy = generate_copy(brief)
            render_video(copy, name)
            print(f"✓ {name} complete")
        except Exception as e:
            print(f"✗ {name} failed: {e}")

def batch_from_csv(csv_file: str):
    """Generate videos from CSV: brief,name"""
    lines = Path(csv_file).read_text().strip().split("\n")[1:]  # Skip header
    for i, line in enumerate(lines, 1):
        brief, name = line.split(",", 1)
        brief = brief.strip()
        name = name.strip()
        print(f"\n[{i}/{len(lines)}] {name}")
        try:
            copy = generate_copy(brief)
            render_video(copy, name)
            print(f"✓ {name} complete")
        except Exception as e:
            print(f"✗ {name} failed: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: batch_ugc_videos.py <file.json|file.csv>")
        print("\nJSON format: [{'brief': '...', 'name': '...'}, ...]")
        print("CSV format: brief,name")
        sys.exit(1)

    file = sys.argv[1]
    if file.endswith(".json"):
        batch_from_json(file)
    elif file.endswith(".csv"):
        batch_from_csv(file)
    else:
        print("File must be .json or .csv")
        sys.exit(1)
