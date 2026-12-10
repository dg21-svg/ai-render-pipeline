# Quick Start

## 1. Start Ollama
```bash
bash /Users/dg21/ai-render-pipeline/startup.sh
```

This will:
- Start Ollama service
- Verify mistral:7b is available
- Display localhost:11434 status

## 2. Generate a render

```bash
python3 /Users/dg21/ai-render-pipeline/render_pipeline.py "a red sphere and a blue cube"
```

Output: `/tmp/blender_output.png`

## Common Scenes

**Simple geometry** (most reliable):
```bash
python3 render_pipeline.py "a red sphere on a blue plane"
python3 render_pipeline.py "a golden cube with a spotlight"
python3 render_pipeline.py "three cylinders in a row"
```

**More complex** (may fail):
```bash
python3 render_pipeline.py "a futuristic city with skyscrapers"
python3 render_pipeline.py "an underwater scene with coral"
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `Cannot connect to Ollama` | Run `startup.sh` first |
| `0 chars generated` | Mistral returned text instead of code. Retry with simpler prompt. |
| `Blender failed to produce output` | Invalid Blender code generated. Retry. |
| Hangs forever | Kill with Ctrl+C. Blender has 120s timeout. |

## Full Documentation

See `README.md` for details on:
- Architecture
- Limitations
- Configuration
- Troubleshooting

## What You Have

✓ **Ollama** - Local LLM inference (mistral:7b)  
✓ **Blender 5.3.1** - Headless 3D rendering  
✓ **Pipeline** - Text prompts → 3D scenes → PNG renders  

**100% offline. All processing on your MacBook Air M2.**

---

Typical workflow:
1. Start Ollama: `bash startup.sh`
2. Render scenes: `python3 render_pipeline.py "your description"`
3. Output appears at: `/tmp/blender_output.png`

**Render time: ~90 seconds per image**
