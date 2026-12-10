#!/usr/bin/env python3
"""Bridge to async Rust renderer. Calls mistral-render binary."""

import subprocess
import os
from pathlib import Path

BINARY = Path(__file__).parent / "target" / "release" / "mistral-render"

def render_async(prompt: str) -> str:
    """Call Rust async pipeline: Mistral → Blender.
    Returns path to rendered PNG."""
    result = subprocess.run(
        [str(BINARY)],
        input=prompt,
        capture_output=True,
        text=True,
        timeout=180
    )

    if result.returncode != 0:
        raise RuntimeError(f"Rust pipeline failed: {result.stderr}")

    output_path = result.stdout.strip()
    if not os.path.exists(output_path):
        raise RuntimeError(f"Render output not found: {output_path}")

    return output_path
