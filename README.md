# AI → Blender Rendering Pipeline

Local offline text-to-3D rendering system combining Ollama (mistral:7b) with Blender 5.3.1.

## Setup

**Prerequisites:**
- Ollama running with mistral:7b model
- Blender 5.3.1 installed
- Python 3.7+

**Start Ollama:**

Via PM2 (recommended—auto-restart on crash):
```bash
pm2 start ecosystem.config.js
```

Or via Homebrew:
```bash
brew services start ollama
ollama pull mistral:7b
```

## Usage

```bash
python3 /Users/dg21/ai-render-pipeline/render_pipeline.py "your scene description"
```

**Output:** `./renders/YYYYMMDD_HHMMSS_prompt_slug.png` (3840×2160 PNG, 2x upscaled via sips)  
**Metadata:** `./renders/YYYYMMDD_HHMMSS_prompt_slug.metadata.json` (AI disclosure info)

## Examples

```bash
# Simple geometry
python3 render_pipeline.py "a blue sphere and a red cube on a checkered floor"

# Complex scenes
python3 render_pipeline.py "a glowing red cube rotating in space"

# Atmospheric
python3 render_pipeline.py "a futuristic city with neon lights and hovering buildings at night"
```

## How It Works

1. **Mistral 7B** generates Blender Python code from your text prompt
2. **Blender** executes the script in headless mode (-b flag)
3. **Renders** to PNG at 1920×1080

**Latency:** ~90 seconds per render (Mistral generation + Blender render)

## Architecture

```
Text Prompt
    ↓
Ollama API (localhost:11434)
    ↓
Mistral 7B generates Python code
    ↓
Blender headless execution (-b -P script.py)
    ↓ 1920×1080 PNG
sips upscale 2x
    ↓
PNG output (/tmp/blender_final.png, 3840×2160)
```

## Limitations

- **Code generation quality:** Mistral sometimes generates invalid Blender Python
- **Complex prompts:** Abstract descriptions may fail; concrete geometries work better
- **No animations:** Single-frame renders only
- **No materials library:** Basic Blender defaults only

## Troubleshooting

**"Cannot render, no camera"**
- Pipeline script handles this automatically

**0 chars generated**
- Mistral returned commentary instead of code
- Retry with simpler prompt: `"a red cube and a blue sphere"`

**Blender hangs**
- Timeout set to 120 seconds
- Check if another Blender instance is running

## Compliance & AI Disclosure

Every render automatically generates a `.metadata.json` sidecar file containing:
- **ai_generated**: True (disclosure flag)
- **disclosure**: "Generated with AI (Mistral 7B, Blender, sips)"
- **prompt**: Original text request
- **timestamp**: When the render was created
- **models**: Version info for all tools used
- **generated_code_chars**: Length of generated Blender code

### Security Gate

Before rendering, `render_pipeline.py` runs an optional security check with SkillSpector:
```bash
python3 security_check.py
```

- **Static analysis only** (--no-llm for speed)
- **Optional**: If SkillSpector is not installed, rendering proceeds normally
- **If installed**: Blocks rendering if risk score > 50 (CAUTION/DO_NOT_INSTALL)
- Checks pipeline code for injection, exfiltration, supply chain, and AST vulnerabilities

To install SkillSpector:
```bash
pip install skillspector
```

### Before Publishing

Verify all renders have valid metadata:
```bash
python3 check_compliance.py
```

Output:
```
[✓] 20261209_213609_a_purple_cube.png
    Disclosure: Generated with AI (Mistral 7B, Blender, sips)
    Prompt: a purple cube...

[✓] All renders are compliant and safe to publish
```

This ensures renders always carry origin/disclosure information for safe public use.

## Configuration

Edit `render_pipeline.py`:
- Change model: `"model": "mistral:7b"` → `"neural-chat"` or `"qwen:0.5b"`
- Change output path: Search `/tmp/blender_output.png`
- Change Ollama host: `http://127.0.0.1:11434`

## System Status

✓ Ollama running (mistral:7b)  
✓ Blender 5.3.1 installed  
✓ Pipeline tested and working  

## Example Renders

- Blue sphere + red cube on checkered floor: ✓ Works
- Golden pyramid on marble floor: ✓ Works
- Futuristic city with neon lights: ✓ Works
- Ancient temple with jungle: ✗ Failed (edge case)

---

**Local AI system**: Completely offline, no external APIs. All inference happens on your MacBook Air M2.
