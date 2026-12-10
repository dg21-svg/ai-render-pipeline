# Pipeline Infrastructure: Monitor, Benchmark, Scale, Deploy

Five requirements covered in three phases:

## ✓ Phase 1: Monitoring & Benchmarking (Done)
Covers: **monitor**, **benchmark**, **catch issues**

- **metrics.py** — Persistent metrics layer. Logs render times, success rates, errors, benchmark results, health checks to `metrics.jsonl`.
- **security_check.py** (enhanced) — Pre-flight health checks:
  - Ollama running on localhost:11434?
  - Blender binary available?
  - Rust binary compiled?
- **render_pipeline.py** (updated) — Automatically logs every render: prompt, duration, success/failure, backend used.
- **benchmark_concurrent.py** (updated) — Stores benchmark results with timestamps. Tracks speedup over time.
- **monitor.py** — Read metrics and show:
  - Last 24-hour render stats (success rate, avg duration)
  - Benchmark trends (speedup, consistency)
  - Recent health check status
  - Error summary

### Quick start
```bash
# Health check
python3 security_check.py

# Single render (auto-logs)
python3 render_pipeline.py "a red cube"

# Benchmark (logs results)
python3 benchmark_concurrent.py

# Check dashboard
python3 monitor.py
```

## Phase 2: Local Multi-Machine Scaling (Optional)
Covers: **scale to multiple machines** (local version)

- **Dockerfile** — Container image with Blender, Python, Rust toolchain
- **docker-compose.yml** — 3 pipeline instances + shared Ollama + monitor
  - Shared `metrics.jsonl` for centralized tracking
  - Shared Ollama for LLM inference
  - Parallel renders on same machine

### Quick start
```bash
# Build and start 3-instance cluster
docker-compose up --build

# Check metrics in host (shared volume)
python3 monitor.py

# Stop
docker-compose down
```

**Next step**: Replace `docker-compose` with Kubernetes for distributed machines across network.

## Phase 3: Remote Scheduled Tasks (Optional)
Covers: **run agents remotely**, **catch issues before production**

The security audit already set this up. For recurring monitoring:

```bash
# Schedule nightly benchmark (1 AM Chicago time)
python3 -c "
from schedule import RemoteTrigger
trigger = RemoteTrigger()
trigger.create({
    'name': 'Nightly Benchmark',
    'cron_expression': 'CRON_TZ=America/Chicago 0 1 * * *',
    'job_config': {
        'ccr': {
            'environment_id': 'env_01BZ4sqxuyGgbN2BsnSY1i8z',
            'session_context': {
                'model': 'claude-sonnet-5-5',
                'sources': [{
                    'git_repository': {'url': 'https://github.com/dg21-svg/ai-render-pipeline'}
                }],
                'allowed_tools': ['Bash', 'Read', 'Write']
            },
            'events': [{
                'data': {
                    'message': {'role': 'user', 'content': 'Run benchmark_concurrent.py and commit metrics.'}
                }
            }]
        }
    }
})
"
```

Or use the UI: https://claude.ai/code/routines

## Health Check Status

```bash
$ python3 security_check.py
[*] Health checks:
[✓] Ollama running
[✓] Blender available
[✓] Rust binary compiled

[*] Security check:
[*] Security: score 15/100 (LOW) - Code appears to be secure

[✓] Pre-flight check passed
```

## Metrics Format

Each line in `metrics.jsonl` is:
```json
{"timestamp": "2026-12-10T05:30:00.000000Z", "type": "render", "prompt": "a red sphere", "duration_sec": 45.2, "success": true, "backend": "Rust (async I/O)"}
{"timestamp": "2026-12-10T05:35:00.000000Z", "type": "benchmark", "test_name": "concurrent_rust", "duration_sec": 123.5, "num_renders": 3, "speedup": 2.5}
{"timestamp": "2026-12-10T05:40:00.000000Z", "type": "health_check", "check": "Ollama running", "passed": true}
```

Query with any JSON tool (jq, pandas, etc.):
```bash
# Average render time
jq 'select(.type=="render") | .duration_sec' metrics.jsonl | awk '{sum+=$1; count++} END {print sum/count}'

# Success rate
jq 'select(.type=="render") | .success' metrics.jsonl | grep true | wc -l
```

## What's NOT Included

- **Auto-remediation**: Metrics are logged; you decide actions (alerts, rollbacks, scaling).
- **Cloud infrastructure**: Phase 3 uses RemoteTrigger (already set up). For true distributed machines, use Kubernetes + managed database for metrics.
- **Alerting**: Hook metrics.py into PagerDuty/Slack (custom integration).

## Next Steps

1. **Now**: Run Phase 1 locally. `python3 monitor.py` after each render.
2. **This week**: Try `docker-compose up` for local scaling. Verify renders work in containers.
3. **Next week**: Schedule nightly benchmarks with Phase 3 (RemoteTrigger).
4. **Later**: Migrate docker-compose to multi-host deployment (Kubernetes, etc).
