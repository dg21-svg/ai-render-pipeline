#!/usr/bin/env python3
"""End-to-end pipeline test: 3D rendering + UGC generation + metrics."""

import subprocess
import json
from pathlib import Path
from datetime import datetime

def test_3d_rendering():
    """Test 3D Blender rendering pipeline."""
    print("\n" + "="*60)
    print("TEST 1: 3D RENDERING PIPELINE")
    print("="*60)

    try:
        result = subprocess.run(
            ["python3", "render_pipeline.py", "a red sphere on a blue plane"],
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode == 0:
            print("✓ Render completed successfully")

            renders = list(Path("renders").glob("*.png"))
            if renders:
                print(f"✓ Generated {len(renders)} render file(s)")
                for r in sorted(renders)[-3:]:
                    size_kb = r.stat().st_size / 1024
                    print(f"  - {r.name} ({size_kb:.1f} KB)")
            return True
        else:
            print(f"✗ Render failed")
            if result.stderr:
                print(f"  stderr: {result.stderr[:300]}")
            return False
    except subprocess.TimeoutExpired:
        print("✗ Render timeout (120s)")
        return False
    except Exception as e:
        print(f"✗ Render error: {e}")
        return False

def test_ugc_generation():
    """Test UGC automation pipeline."""
    print("\n" + "="*60)
    print("TEST 2: UGC GENERATION PIPELINE")
    print("="*60)

    test_product = "Eco-friendly water bottle, stainless steel, 32oz"

    try:
        result = subprocess.run(
            ["python3", "generate_ugc_video.py", test_product, f"test-ugc-{datetime.now().strftime('%H%M%S')}"],
            capture_output=True,
            text=True,
            timeout=120
        )

        output_lines = result.stdout.strip().split("\n")

        if "✓ Generated:" in result.stdout and "✓ Video ready:" in result.stdout:
            print("✓ UGC generation completed")

            for line in output_lines:
                if "✓ Generated:" in line:
                    print(f"  Copy: {line.split('✓ Generated: ')[1]}")
                if "✓ Video ready:" in line:
                    video_path = line.split("✓ Video ready: ")[1]
                    video_file = Path(video_path)
                    if video_file.exists():
                        size_kb = video_file.stat().st_size / 1024
                        print(f"  File: {video_file.name} ({size_kb:.1f} KB)")
                    return True
        else:
            print(f"✗ UGC generation failed")
            return False

    except subprocess.TimeoutExpired:
        print("✗ UGC generation timeout (120s)")
        return False
    except Exception as e:
        print(f"✗ UGC error: {e}")
        return False

def test_metrics_logging():
    """Test metrics collection and dashboard."""
    print("\n" + "="*60)
    print("TEST 3: METRICS LOGGING")
    print("="*60)

    try:
        metrics_file = Path("metrics.jsonl")

        if metrics_file.exists():
            lines = metrics_file.read_text().strip().split("\n")
            if lines:
                print(f"✓ Metrics file exists ({len(lines)} entries)")

                last_entry = json.loads(lines[-1])
                print(f"  Latest: {last_entry.get('type', 'unknown')} @ {last_entry.get('timestamp', 'N/A')}")

                by_type = {}
                for line in lines:
                    entry = json.loads(line)
                    t = entry.get('type', 'unknown')
                    by_type[t] = by_type.get(t, 0) + 1

                for t, count in sorted(by_type.items()):
                    print(f"  {t}: {count} entries")

                return True
        else:
            print("⚠ Metrics file not found (create on first render)")
            return True

    except Exception as e:
        print(f"✗ Metrics error: {e}")
        return False

def test_dependencies():
    """Check required dependencies."""
    print("\n" + "="*60)
    print("TEST 0: DEPENDENCIES")
    print("="*60)

    deps = {
        "node": "node --version",
        "npm": "npm --version",
        "python3": "python3 --version",
        "blender": "blender --version",
        "ollama": "ollama --version"
    }

    all_ok = True
    for name, cmd in deps.items():
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version = result.stdout.strip().split("\n")[0]
                print(f"✓ {name}: {version[:50]}")
            else:
                print(f"⚠ {name}: not found or error")
                all_ok = False
        except:
            print(f"⚠ {name}: check failed")
            all_ok = False

    return all_ok

def main():
    print("\n" + "🚀 AI RENDER PIPELINE - END-TO-END TEST")
    print("="*60)

    results = {}

    results["dependencies"] = test_dependencies()
    results["3d_rendering"] = test_3d_rendering()
    results["ugc_generation"] = test_ugc_generation()
    results["metrics"] = test_metrics_logging()

    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test}")

    print(f"\nResult: {passed}/{total} tests passed")

    if passed == total:
        print("\n✅ ALL SYSTEMS GO - Full pipeline operational")
        return 0
    elif passed >= total - 1:
        print("\n⚠️  MOSTLY WORKING - Check warnings above")
        return 1
    else:
        print("\n❌ FAILURES DETECTED - Debug and retry")
        return 2

if __name__ == "__main__":
    import sys
    sys.exit(main())
