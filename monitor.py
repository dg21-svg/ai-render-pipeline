#!/usr/bin/env python3
"""Monitor pipeline health: render success rate, avg time, benchmark trends."""

import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
from metrics import MetricsLogger


def load_metrics(log_file: str = "metrics.jsonl") -> list:
    """Load all events from metrics log."""
    events = []
    log_path = Path(log_file)

    if not log_path.exists():
        return events

    with open(log_path, 'r') as f:
        for line in f:
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

    return events


def analyze_renders(events: list, hours: int = 24) -> dict:
    """Analyze render performance over last N hours."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    renders = [
        e for e in events
        if e.get("type") == "render" and
        datetime.fromisoformat(e.get("timestamp", "").rstrip("Z")) > cutoff
    ]

    if not renders:
        return {"renders": 0, "success_rate": 0, "avg_duration": 0}

    successful = sum(1 for r in renders if r.get("success"))
    total_duration = sum(r.get("duration_sec", 0) for r in renders)

    return {
        "renders": len(renders),
        "successful": successful,
        "failed": len(renders) - successful,
        "success_rate": round(successful / len(renders) * 100, 1),
        "avg_duration": round(total_duration / len(renders), 2),
        "by_backend": {
            "rust": len([r for r in renders if "Rust" in r.get("backend", "")]),
            "python": len([r for r in renders if "Python" in r.get("backend", "")]),
        }
    }


def analyze_benchmarks(events: list, hours: int = 24) -> dict:
    """Analyze benchmark trends over last N hours."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    benchmarks = [
        e for e in events
        if e.get("type") == "benchmark" and
        datetime.fromisoformat(e.get("timestamp", "").rstrip("Z")) > cutoff
    ]

    if not benchmarks:
        return {"benchmarks": 0, "latest_speedup": None}

    concurrent = [b for b in benchmarks if "concurrent" in b.get("test_name", "")]
    if concurrent:
        speedups = [b.get("speedup") for b in concurrent if b.get("speedup")]
        return {
            "benchmarks": len(benchmarks),
            "latest_speedup": round(speedups[-1], 2) if speedups else None,
            "avg_speedup": round(sum(speedups) / len(speedups), 2) if speedups else None,
            "best_speedup": round(max(speedups), 2) if speedups else None,
        }

    return {"benchmarks": len(benchmarks), "latest_speedup": None}


def analyze_health(events: list, hours: int = 1) -> dict:
    """Analyze health check status (most recent in last N hours)."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    checks = [
        e for e in events
        if e.get("type") == "health_check" and
        datetime.fromisoformat(e.get("timestamp", "").rstrip("Z")) > cutoff
    ]

    # Group by check name, keep most recent
    latest = {}
    for check in sorted(checks, key=lambda e: e.get("timestamp")):
        latest[check.get("check")] = check.get("passed")

    return {
        "checks": len(latest),
        "passed": sum(1 for v in latest.values() if v),
        "failed": sum(1 for v in latest.values() if not v),
        "details": latest,
    }


def main():
    print("[*] Pipeline Monitoring Dashboard\n")

    events = load_metrics()
    if not events:
        print("[!] No metrics found. Run render_pipeline.py or benchmark_concurrent.py first.")
        return

    print(f"[*] Total events: {len(events)}\n")

    # 24-hour render stats
    print("[*] Last 24 hours:")
    renders_24h = analyze_renders(events, hours=24)
    print(f"  Renders: {renders_24h['renders']} ({renders_24h.get('successful', 0)} OK, {renders_24h.get('failed', 0)} failed)")
    print(f"  Success rate: {renders_24h['success_rate']}%")
    print(f"  Avg duration: {renders_24h['avg_duration']}s")
    if renders_24h['by_backend']:
        print(f"  By backend: {renders_24h['by_backend']}\n")

    # Benchmark trends
    print("[*] Benchmark trends (24h):")
    benchmarks = analyze_benchmarks(events, hours=24)
    if benchmarks['benchmarks'] > 0:
        print(f"  Total runs: {benchmarks['benchmarks']}")
        if benchmarks['latest_speedup']:
            print(f"  Latest speedup: {benchmarks['latest_speedup']}x")
        if benchmarks['avg_speedup']:
            print(f"  Avg speedup: {benchmarks['avg_speedup']}x")
        if benchmarks['best_speedup']:
            print(f"  Best speedup: {benchmarks['best_speedup']}x\n")
    else:
        print("  No benchmarks run yet\n")

    # Health checks
    print("[*] Recent health checks (1h):")
    health = analyze_health(events, hours=1)
    if health['checks'] > 0:
        print(f"  Checks: {health['passed']} passed, {health['failed']} failed")
        for check, passed in health['details'].items():
            status = "[✓]" if passed else "[✗]"
            print(f"    {status} {check}")
    else:
        print("  No health checks run yet\n")

    # Recent errors
    renders = [e for e in events if e.get("type") == "render"]
    errors = [e for e in renders if not e.get("success")]
    if errors:
        print(f"\n[*] Recent errors ({len(errors)} total):")
        for err in errors[-3:]:
            print(f"  {err.get('timestamp')}: {err.get('error', 'unknown')[:60]}")


if __name__ == "__main__":
    main()
