#!/usr/bin/env python3
"""Benchmark: concurrent Rust async vs sequential Python sync."""

import sys
import time
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from render_pipeline import render_scene
from metrics import MetricsLogger

metrics = MetricsLogger("metrics.jsonl")

def benchmark_concurrent_rust(prompts: list[str], workers: int = 3) -> float:
    """Render multiple scenes concurrently using async Rust binary."""
    start = time.time()

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(render_scene, prompt, use_rust=True)
            for prompt in prompts
        ]
        for future in as_completed(futures):
            try:
                result = future.result()
                if result:
                    print(f"  [✓] {result}")
            except Exception as e:
                print(f"  [✗] {e}")

    return time.time() - start

def benchmark_sequential_python(prompts: list[str]) -> float:
    """Render multiple scenes sequentially using sync Python."""
    start = time.time()

    for prompt in prompts:
        try:
            result = render_scene(prompt, use_rust=False)
            if result:
                print(f"  [✓] {result}")
        except Exception as e:
            print(f"  [✗] {e}")

    return time.time() - start

def main():
    # Test prompts (simple to avoid generation variance)
    prompts = [
        "a cube",
        "a sphere on a plane",
        "two cylinders",
    ]

    print("[*] Benchmark: Concurrent Rust vs Sequential Python\n")

    # Warm up Rust binary
    print("[*] Warming up Rust binary...")
    render_scene(prompts[0], use_rust=True)
    print()

    print("[*] Sequential Python (sync):")
    py_time = benchmark_sequential_python(prompts)
    print(f"[✓] Time: {py_time:.1f}s\n")

    print("[*] Concurrent Rust (async, 3 workers):")
    rust_time = benchmark_concurrent_rust(prompts, workers=3)
    print(f"[✓] Time: {rust_time:.1f}s\n")

    speedup = py_time / rust_time
    print(f"[*] Summary:")
    print(f"  Python (sequential): {py_time:.1f}s")
    print(f"  Rust (concurrent):   {rust_time:.1f}s")
    print(f"  Speedup:             {speedup:.2f}x")
    print(f"\n[✓] Rust async + concurrent spawning {speedup:.1f}x faster!")

    # Log benchmark results
    metrics.log_benchmark("sequential_python", py_time, len(prompts))
    metrics.log_benchmark("concurrent_rust", rust_time, len(prompts), speedup)

    # Show metrics summary
    print(f"\n[*] Metrics written to metrics.jsonl")
    summary = metrics.summary(limit=5)
    print(f"[*] Recent events: {summary['total_events']} total, {summary['successful_renders']} successful renders")

if __name__ == "__main__":
    main()
