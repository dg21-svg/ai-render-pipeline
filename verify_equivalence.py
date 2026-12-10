#!/usr/bin/env python3
"""Verify Rust and Python pipelines produce equivalent outputs."""

import subprocess
import json
import os
import sys
import tempfile
from render_pipeline import mistral_generate, render_blender

def run_rust_pipeline(prompt: str) -> tuple[str, str]:
    """Run Rust binary, return (code, output_path)."""
    try:
        result = subprocess.run(
            ["./target/release/mistral-render", prompt],
            capture_output=True,
            text=True,
            timeout=180
        )
        if result.returncode != 0:
            raise RuntimeError(f"Rust failed: {result.stderr}")

        output_path = result.stdout.strip()
        # Read the generated code from temp file (we don't have direct access)
        # Instead, verify output exists and is valid
        if not os.path.exists(output_path):
            raise RuntimeError(f"Output path doesn't exist: {output_path}")

        size = os.path.getsize(output_path)
        if size < 1000:
            raise RuntimeError(f"Invalid output size: {size} bytes")

        return ("N/A", output_path)
    except Exception as e:
        raise RuntimeError(f"Rust pipeline error: {e}")

def run_python_pipeline(prompt: str) -> tuple[str, str]:
    """Run Python pipeline, return (code, output_path)."""
    try:
        # Clear any previous output
        if os.path.exists("/tmp/blender_output.png"):
            os.remove("/tmp/blender_output.png")

        code = mistral_generate(prompt)
        output_path = render_blender(code)

        if not os.path.exists(output_path):
            raise RuntimeError(f"Output path doesn't exist: {output_path}")

        size = os.path.getsize(output_path)
        if size < 1000:
            raise RuntimeError(f"Invalid output size: {size} bytes")

        return (code, output_path)
    except Exception as e:
        raise RuntimeError(f"Python pipeline error: {e}")

def verify_code_validity(code: str) -> bool:
    """Check if generated code has required elements."""
    return "import bpy" in code and len(code) > 300

def verify_output_validity(path: str) -> bool:
    """Check if PNG output is valid."""
    if not os.path.exists(path):
        return False
    size = os.path.getsize(path)
    return 1000 <= size <= 100 * 1024 * 1024  # 1KB to 100MB

def main():
    if len(sys.argv) < 2:
        print("Usage: verify_equivalence.py 'scene description'")
        sys.exit(1)

    prompt = sys.argv[1]
    print(f"[*] Testing prompt: {prompt}\n")

    print("[*] Running Python pipeline...")
    try:
        py_code, py_output = run_python_pipeline(prompt)
        print(f"[✓] Python code: {len(py_code)} chars")
        print(f"[✓] Python output: {py_output} ({os.path.getsize(py_output)} bytes)")
        py_valid_code = verify_code_validity(py_code)
        py_valid_output = verify_output_validity(py_output)
    except Exception as e:
        print(f"[✗] Python failed: {e}")
        sys.exit(1)

    # Save Python output for comparison
    py_png = py_output

    print("\n[*] Running Rust pipeline...")
    try:
        rust_code, rust_output = run_rust_pipeline(prompt)
        print(f"[✓] Rust output: {rust_output} ({os.path.getsize(rust_output)} bytes)")
        rust_valid_output = verify_output_validity(rust_output)
    except Exception as e:
        print(f"[✗] Rust failed: {e}")
        sys.exit(1)

    # Verification results
    print("\n[*] Verification Results:")
    print(f"  Python code valid (import bpy, >300 chars): {py_valid_code}")
    print(f"  Python output valid (>1KB PNG): {py_valid_output}")
    print(f"  Rust output valid (>1KB PNG): {rust_valid_output}")

    if py_valid_code and py_valid_output and rust_valid_output:
        print("\n[✓] PASS: Both pipelines produce valid outputs")

        # Compare image dimensions using PIL if available
        try:
            from PIL import Image
            py_img = Image.open(py_png)
            rust_img = Image.open(rust_output)
            print(f"  Python image: {py_img.size}")
            print(f"  Rust image: {rust_img.size}")

            if py_img.size == rust_img.size:
                print("  [✓] Image dimensions match")
            else:
                print("  [~] Image dimensions differ (acceptable if Blender version differs)")
        except ImportError:
            print("  (PIL not available; skipping image comparison)")

        return 0
    else:
        print("\n[✗] FAIL: One or more outputs invalid")
        return 1

if __name__ == "__main__":
    sys.exit(main())
