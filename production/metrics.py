#!/usr/bin/env python3
"""Metrics persistence: render times, errors, success rates, resource usage."""

import json
import os
from datetime import datetime
from pathlib import Path


class MetricsLogger:
    """Log render metrics to metrics.jsonl for trending and monitoring."""

    def __init__(self, log_file: str = "metrics.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log_render(self, prompt: str, duration_sec: float, success: bool, error: str = None,
                   model: str = "mistral:7b", backend: str = "rust"):
        """Log a single render attempt."""
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "type": "render",
            "prompt": prompt[:100],  # First 100 chars for readability
            "duration_sec": round(duration_sec, 2),
            "success": success,
            "error": error,
            "model": model,
            "backend": backend,
        }
        self._write(event)

    def log_benchmark(self, test_name: str, duration_sec: float, num_renders: int, speedup: float = None):
        """Log a benchmark result."""
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "type": "benchmark",
            "test_name": test_name,
            "duration_sec": round(duration_sec, 2),
            "num_renders": num_renders,
            "speedup": round(speedup, 2) if speedup else None,
        }
        self._write(event)

    def log_health_check(self, check_name: str, passed: bool, details: str = None):
        """Log a health check result."""
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "type": "health_check",
            "check": check_name,
            "passed": passed,
            "details": details,
        }
        self._write(event)

    def _write(self, event: dict):
        """Append event to metrics log."""
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(event) + '\n')

    def summary(self, limit: int = 10) -> dict:
        """Read last N events and return summary stats."""
        if not self.log_file.exists():
            return {"total_events": 0, "recent": []}

        events = []
        with open(self.log_file, 'r') as f:
            for line in f:
                if line.strip():
                    try:
                        events.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass

        renders = [e for e in events if e.get("type") == "render"]
        successful = sum(1 for e in renders if e.get("success"))

        return {
            "total_events": len(events),
            "total_renders": len(renders),
            "successful_renders": successful,
            "success_rate": round(successful / len(renders) * 100, 1) if renders else 0,
            "avg_duration_sec": round(sum(e.get("duration_sec", 0) for e in renders) / len(renders), 2) if renders else 0,
            "recent_events": events[-limit:],
        }
