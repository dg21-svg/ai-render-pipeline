#!/usr/bin/env python3
"""
Generate UGC videos end-to-end: product brief → Claude copy → HyperFrames render → MP4
"""
import json
import subprocess
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
from magpie_lvm import call_magpie_gateway, call_ollama

TEMPLATES_DIR = Path(__file__).parent / "hyperframes-templates"
OUTPUT_DIR = Path(__file__).parent / "ugc-videos"
OUTPUT_DIR.mkdir(exist_ok=True)

def generate_copy(product_brief: str) -> dict:
    """Generate product name, tagline, and CTA using Claude or Ollama."""
    prompt = f"""You are a UGC copywriter. Given this product brief, generate punchy, viral-worthy copy for a 15-second ad video.

Product brief: {product_brief}

Respond with ONLY valid JSON (no markdown, no extra text):
{{"product_name": "2-3 words, catchy", "tagline": "One compelling line about the benefit", "cta": "2-3 word action (Shop Now, Get Started, Learn More, etc.)"}}"""

    result = call_magpie_gateway(prompt)
    if not result:
        result = call_ollama(prompt)

    if not result:
        raise Exception("Failed to generate copy - MAGPIE and Ollama both unavailable")

    text = result.strip()
    if text.startswith("```json"):
        text = text[7:-3]
    elif text.startswith("```"):
        text = text[3:-3]

    return json.loads(text)

def render_video(copy: dict, output_name: str) -> Path:
    """Inject copy into template and render to MP4."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Copy template
        shutil.copytree(TEMPLATES_DIR, tmpdir / "project", dirs_exist_ok=True)

        # Read and modify index.html
        html_path = tmpdir / "project" / "index.html"
        html = html_path.read_text()

        html = html.replace(
            '<div id="product-name" data-start="0" data-duration="15">Your Product</div>',
            f'<div id="product-name" data-start="0" data-duration="15">{copy["product_name"]}</div>'
        )
        html = html.replace(
            '<div id="tagline" data-start="2" data-duration="13">Tagline goes here</div>',
            f'<div id="tagline" data-start="2" data-duration="13">{copy["tagline"]}</div>'
        )
        html = html.replace(
            '<div id="cta" data-start="10" data-duration="5">Shop Now</div>',
            f'<div id="cta" data-start="10" data-duration="5">{copy["cta"]}</div>'
        )

        html_path.write_text(html)

        # Render
        result = subprocess.run(
            ["npx", "hyperframes", "render", "--quality", "standard", "--fps", "30"],
            cwd=tmpdir / "project",
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise Exception(f"Render failed: {result.stderr}")

        # Find and move output
        renders_dir = tmpdir / "project" / "renders"
        mp4_files = list(renders_dir.glob("*.mp4"))
        if not mp4_files:
            raise Exception("No MP4 file generated")

        output_path = OUTPUT_DIR / f"{output_name}.mp4"
        shutil.copy(mp4_files[0], output_path)
        return output_path

def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage: generate_ugc_video.py <product_brief> [output_name]")
        print("Example: generate_ugc_video.py 'Sustainable phone case, eco-friendly material' my-phone-case")
        sys.exit(1)

    product_brief = sys.argv[1]
    output_name = sys.argv[2] if len(sys.argv) > 2 else f"ugc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    print(f"📝 Generating copy for: {product_brief}")
    copy = generate_copy(product_brief)
    print(f"✓ Generated: {copy['product_name']} | {copy['tagline']} | {copy['cta']}")

    print(f"🎬 Rendering video...")
    video_path = render_video(copy, output_name)
    print(f"✓ Video ready: {video_path}")
    print(f"\nUpload to TikTok/Instagram/YouTube Shorts:")
    print(f"  {video_path}")

if __name__ == "__main__":
    main()
