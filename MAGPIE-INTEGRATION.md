# MAGPIE LLM Failover Integration

**What it does:** Routes code generation through MAGPIE's gateway, which pools multiple LLM providers (Claude, Kimi, Mistral). If one provider fails or is slow, automatically tries the next.

## Quick Start

### 1. Configure MAGPIE with API keys
```bash
# Start MAGPIE
open -a magpie
# or
magpie web
```

Then in the MAGPIE UI:
- **Settings > Providers > Anthropic** — Add Claude API key
- **Settings > Providers > Kimi** (optional) — Add Kimi API key

MAGPIE will keep Mistral/Ollama as the primary, with Claude/Kimi as fallback.

### 2. Start MAGPIE gateway
```bash
./start-magpie.sh
# Or manually:
magpie web --addr localhost:3000 --no-open
```

MAGPIE gateway will be available at `http://localhost:3000`

### 3. Use in pipeline with MAGPIE routing

**Single render with MAGPIE failover:**
```bash
python3 render_pipeline.py "a tall sphere" --use-magpie
```

**Programmatically:**
```python
from render_pipeline import render_scene

# Use MAGPIE (tries Claude, then Kimi, then Mistral)
result = render_scene("a red cube", use_magpie=True)

# Or keep using Ollama directly
result = render_scene("a red cube", use_magpie=False)
```

## How It Works

**Provider chain:**
1. **MAGPIE gateway** tries Claude API (fastest, most capable)
2. Falls back to **Kimi** (Chinese LLM, good fallback)
3. Falls back to **Ollama/Mistral 7B** (always available locally)

**If MAGPIE gateway is down:**
Automatically falls back to direct Ollama calls.

## Monitoring

Check metrics to see which provider was used:
```bash
python3 -c "
import json
with open('metrics.jsonl') as f:
    for line in f:
        e = json.loads(line)
        if e.get('type') == 'render':
            print(f\"{e['timestamp']}: {e['backend']} - {'✓' if e['success'] else '✗'}\")
"
```

## Troubleshooting

**MAGPIE gateway not responding?**
```bash
curl http://localhost:3000/health
# If fails, restart:
./start-magpie.sh
```

**API keys not configured?**
- Open MAGPIE UI: `open -a magpie`
- Go to Settings > Providers
- Add Claude, Kimi, or other provider keys

**Still using Ollama directly?**
- Make sure MAGPIE is running: `magpie web`
- Pass `use_magpie=True` to `render_scene()`

## Cost implications

- **Claude API calls** — Charged per token (see Anthropic pricing)
- **Kimi API calls** — Charged per request
- **Ollama (local)** — Free, but slower

MAGPIE will route to Claude first (best quality), then fallback to free Ollama if Claude quota is exhausted or API key missing.

## Next: Scheduled MAGPIE runs

Add to benchmark scheduling (Phase 3) to compare providers:
```bash
magpie claude-code "run benchmark_concurrent.py --use-magpie"
```

This will log which provider was used for each render, showing availability and performance.
