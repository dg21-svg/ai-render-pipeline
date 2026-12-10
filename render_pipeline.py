#!/usr/bin/env python3
"""Mistral → Blender rendering pipeline (async Rust with Python orchestration)"""

import subprocess
import json
import sys
import tempfile
import os
import time
import hashlib
from datetime import datetime
from security_check import run_security_check
from rust_bridge import render_async
from metrics import MetricsLogger

metrics = MetricsLogger("metrics.jsonl")

def mistral_generate(prompt: str, retry: int = 2) -> str:
    """Generate Blender Python script from mistral:7b with retry + validation"""
    request = {
        "model": "mistral:7b",
        "prompt": f"""Generate ONLY valid Blender Python code. No explanations, no comments.
Create scene: {prompt}

Your code MUST:
1. Start with: import bpy
2. Set output: bpy.context.scene.render.filepath = '/tmp/blender_output.png'
3. Clear scene: bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
4. Create geometry using ONLY these valid operators:
   - bpy.ops.mesh.primitive_cube_add()
   - bpy.ops.mesh.primitive_uv_sphere_add()
   - bpy.ops.mesh.primitive_cylinder_add()
   - bpy.ops.mesh.primitive_plane_add()
   NO OTHER OPERATORS. Use materials/rotation instead of different primitives.
5. Add lighting: bpy.ops.object.light_add(type='SUN')
6. Add camera: bpy.ops.object.camera_add(); bpy.context.scene.camera = bpy.context.object
7. End with: bpy.ops.render.render(write_still=True)

Code only:""",
        "stream": True
    }

    for attempt in range(retry):
        try:
            response = subprocess.run(
                ["curl", "-s", "-X", "POST", "-d", "@-", "http://127.0.0.1:11434/api/generate"],
                input=json.dumps(request).encode(),
                capture_output=True,
                timeout=120
            )

            text = ""
            for line in response.stdout.decode().strip().split('\n'):
                if line:
                    try:
                        text += json.loads(line)["response"]
                    except (json.JSONDecodeError, KeyError):
                        pass

            text = text.strip()
            if text.startswith("```"):
                text = text[3:].lstrip("\n")
            if text.endswith("```"):
                text = text[:-3].rstrip("\n")

            # Validation: must contain import bpy and have substance
            if "import bpy" in text[:200] and len(text) > 300:
                return text
            elif attempt < retry - 1:
                print(f"[!] Code validation failed ({len(text)} chars), retrying...")
                time.sleep(1)
                continue
            else:
                raise ValueError(f"Generated code invalid or too short ({len(text)} chars)")

        except subprocess.TimeoutExpired:
            raise RuntimeError("Mistral API timeout (>120s)")
        except Exception as e:
            if attempt < retry - 1:
                print(f"[!] Generation error: {e}, retrying...")
                time.sleep(1)
                continue
            else:
                raise

    raise RuntimeError("Failed to generate valid code")

def render_blender(script_code: str) -> str:
    """Execute Blender script with output validation"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(script_code.strip())
        script_path = f.name

    try:
        result = subprocess.run(
            ["blender", "-b", "-P", script_path],
            capture_output=True,
            timeout=120,
            text=True
        )

        output_path = "/tmp/blender_output.png"

        # Verify output exists
        if not os.path.exists(output_path):
            stderr = result.stderr or "unknown error"
            raise RuntimeError(f"Blender failed to produce output: {stderr}")

        size = os.path.getsize(output_path)
        if size < 1000:
            raise RuntimeError(f"Output invalid (size: {size} bytes)")

        return output_path

    except subprocess.TimeoutExpired:
        raise RuntimeError("Blender render timeout (>120s)")
    finally:
        if os.path.exists(script_path):
            os.unlink(script_path)

def post_process_with_sips(input_path: str, output_path: str) -> bool:
    """Upscale 2x using macOS sips tool. Returns True if successful, False to use original."""
    try:
        # sips resizes in-place, so copy first
        import shutil
        shutil.copy(input_path, output_path)
        # Upscale 2x (1920x1080 → 3840x2160)
        subprocess.run(
            ["sips", "-z", "2160", "3840", output_path],
            check=True,
            timeout=30,
            capture_output=True
        )
        size = os.path.getsize(output_path)
        if size > 1024:
            return True
        return False
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, Exception):
        return False

def render_scene(prompt: str, output_dir: str = None, use_rust: bool = True, use_magpie: bool = False) -> str:
    """Render a single scene and return final output path. Returns None if failed."""
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), "renders")

    os.makedirs(output_dir, exist_ok=True)

    start_time = time.time()
    backend = "Rust (async I/O)" if use_rust else "Python (sync)"

    try:
        if use_magpie:
            # Use MAGPIE for LLM provider routing (Claude/Kimi fallback)
            print(f"[*] Generating Blender code (MAGPIE gateway)...")
            from magpie_lvm import generate_blender_code
            script = generate_blender_code(prompt)
            script_len = len(script)
            print(f"[✓] Generated {script_len} chars")
            temp_output = render_blender(script)
        elif use_rust:
            # Use async Rust binary (connection pooling + tokio subprocess)
            print(f"[*] Generating Blender code (async Rust)...")
            temp_output = render_async(prompt)
            script_len = "N/A"  # Rust doesn't expose code length
            print(f"[✓] Generated and rendered")
        else:
            # Fallback to sync Python
            script = mistral_generate(prompt)
            script_len = len(script)
            print(f"[✓] Generated {script_len} chars")
            temp_output = render_blender(script)

        size_mb = os.path.getsize(temp_output) / (1024 * 1024)
        print(f"[✓] Rendered: {size_mb:.1f} MB")

        # Generate output filename: timestamp + prompt slug
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prompt_slug = prompt[:30].lower().replace(" ", "_")[:20]
        filename = f"{timestamp}_{prompt_slug}.png"
        final_output = os.path.join(output_dir, filename)

        print(f"[*] Post-processing (2x upscale)...")
        if post_process_with_sips(temp_output, final_output):
            size_mb = os.path.getsize(final_output) / (1024 * 1024)
            print(f"[✓] Enhanced: {final_output} ({size_mb:.1f} MB, 3840×2160)")
        else:
            print(f"[~] Post-processing skipped; using original render")

        # Write compliance metadata sidecar
        backend = "Rust (async I/O)" if use_rust else "Python (sync)"
        metadata = {
            "ai_generated": True,
            "disclosure": f"Generated with AI ({backend}, Mistral 7B, Blender, sips)",
            "prompt": prompt,
            "timestamp": timestamp,
            "models": {
                "code_generation": "mistral:7b",
                "rendering": "Blender 5.3.1",
                "upscaling": "macOS sips 2x"
            },
            "backend": backend,
            "output_path": final_output
        }
        if script_len != "N/A":
            metadata["generated_code_chars"] = script_len

        metadata_path = final_output.replace('.png', '.metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"[✓] Metadata: {metadata_path}")

        duration = time.time() - start_time
        metrics.log_render(prompt, duration, success=True, backend=backend)
        return final_output
    except Exception as e:
        print(f"[✗] Render failed: {e}")
        duration = time.time() - start_time
        metrics.log_render(prompt, duration, success=False, error=str(e), backend=backend)
        return None

def main():
    if len(sys.argv) < 2:
        print("Usage: render_pipeline.py 'scene description' ['another scene' ...]")
        print("Single: render_pipeline.py 'a red sphere on a blue plane'")
        print("Batch:  render_pipeline.py 'scene 1' 'scene 2' 'scene 3'")
        sys.exit(1)

    prompts = sys.argv[1:]

    # Pre-flight security check
    if not run_security_check():
        print("[✗] Rendering blocked by security check")
        sys.exit(1)

    if len(prompts) == 1:
        # Single prompt
        prompt = prompts[0]
        print(f"[*] Scene: {prompt}")
        print(f"[*] Generating Blender code...")
        result = render_scene(prompt)
        sys.exit(0 if result else 1)
    else:
        # Batch rendering
        print(f"[*] Batch rendering {len(prompts)} scenes...\n")

        results = []
        for i, prompt in enumerate(prompts, 1):
            print(f"[{i}/{len(prompts)}] Scene: {prompt}")
            print(f"[*] Generating Blender code...")
            result = render_scene(prompt)
            results.append((prompt, result))
            print()

        # Summary
        print("[*] Batch complete:")
        successful = sum(1 for _, r in results if r)
        for prompt, result in results:
            status = "✓" if result else "✗"
            print(f"  {status} {prompt[:50]}")
            if result:
                print(f"      → {result}")

        print(f"\n[✓] {successful}/{len(prompts)} renders completed")

if __name__ == "__main__":
    main()
