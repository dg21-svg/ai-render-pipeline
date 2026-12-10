#!/usr/bin/env python3
"""Bridge to async Rust renderer. Calls mistral-render binary."""

import subprocess
import json
import os
from pathlib import Path

BINARY = Path(__file__).parent / "target" / "release" / "mistral-render"

def mistral_generate(prompt: str) -> str:
    """Call Rust async mistral_generate."""
    result = subprocess.run(
        [str(BINARY), "generate", prompt],
        capture_output=True,
        text=True,
        timeout=120
    )

    if result.returncode != 0:
        raise RuntimeError(f"Rust generate failed: {result.stderr}")

    return result.stdout.strip()

def render_blender_async(script_code: str) -> str:
    """Call Rust async render_blender (requires Blender to be in PATH)."""
    # Write code to temp file for Rust to use
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(script_code.strip())
        temp_path = f.name

    try:
        result = subprocess.run(
            [str(BINARY), "render", "dummy"],  # prompt is ignored, uses temp file
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:
            raise RuntimeError(f"Rust render failed: {result.stderr}")

        output_path = result.stdout.strip()
        if not os.path.exists(output_path):
            raise RuntimeError(f"Render output not found: {output_path}")

        return output_path
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)
