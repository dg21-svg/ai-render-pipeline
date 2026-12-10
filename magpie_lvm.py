#!/usr/bin/env python3
"""LLM code generation with MAGPIE failover (Claude/Kimi/Mistral)"""

import subprocess
import json
import sys
import time


def call_magpie_gateway(prompt: str, timeout: int = 120) -> str:
    """Call MAGPIE's LLM gateway (tries multiple providers via MAGPIE)."""
    try:
        request = {
            "model": "claude-opus",  # MAGPIE will pool available models
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2000,
        }
        response = subprocess.run(
            ["curl", "-s", "-X", "POST", "-d", "@-", "http://127.0.0.1:3000/v1/messages"],
            input=json.dumps(request).encode(),
            capture_output=True,
            timeout=timeout
        )
        if response.returncode == 0:
            data = json.loads(response.stdout.decode())
            if "content" in data and len(data["content"]) > 0:
                return data["content"][0].get("text", "")
    except Exception as e:
        # Gateway not running or unreachable
        pass
    return None


def call_ollama(prompt: str, retry: int = 2, timeout: int = 120) -> str:
    """Call Ollama (Mistral 7B) as primary."""
    request = {
        "model": "mistral:7b",
        "prompt": prompt,
        "stream": True
    }

    for attempt in range(retry):
        try:
            response = subprocess.run(
                ["curl", "-s", "-X", "POST", "-d", "@-", "http://127.0.0.1:11434/api/generate"],
                input=json.dumps(request).encode(),
                capture_output=True,
                timeout=timeout
            )

            text = ""
            for line in response.stdout.decode().strip().split('\n'):
                if line:
                    try:
                        text += json.loads(line)["response"]
                    except (json.JSONDecodeError, KeyError):
                        pass

            return text.strip() if text else None
        except subprocess.TimeoutExpired:
            continue
        except Exception as e:
            continue

    return None


def generate_blender_code(prompt: str) -> str:
    """
    Generate Blender code with failover chain:
    1. Try MAGPIE gateway (Claude/Kimi available as fallback)
    2. Fall back to Ollama (Mistral 7B)
    """
    system_prompt = f"""Generate ONLY valid Blender Python code. No explanations, no comments.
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
5. Add lighting: bpy.ops.object.light_add(type='SUN')
6. Add camera: bpy.ops.object.camera_add(); bpy.context.scene.camera = bpy.context.object
7. End with: bpy.ops.render.render(write_still=True)

Code only:"""

    # Try MAGPIE first
    print(f"[*] Trying MAGPIE gateway...")
    code = call_magpie_gateway(system_prompt)
    if code:
        print(f"[✓] Generated via MAGPIE")
        return code

    # Fall back to Ollama
    print(f"[*] MAGPIE unavailable, using Ollama...")
    code = call_ollama(system_prompt)
    if code:
        print(f"[✓] Generated via Ollama")
        return code

    raise RuntimeError("All LLM providers failed")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: magpie_lvm.py 'scene description'")
        sys.exit(1)

    prompt = sys.argv[1]
    try:
        code = generate_blender_code(prompt)
        print(code)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
