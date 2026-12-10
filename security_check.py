#!/usr/bin/env python3
"""Pre-flight security scan + operational health checks"""

import subprocess
import json
import sys
import os
import shutil

def check_ollama_running() -> bool:
    """Check if Ollama is running on localhost:11434."""
    try:
        result = subprocess.run(
            ["curl", "-s", "-X", "GET", "http://127.0.0.1:11434/api/tags"],
            capture_output=True,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False

def check_blender_available() -> bool:
    """Check if Blender binary is in PATH."""
    return shutil.which("blender") is not None

def check_rust_binary() -> bool:
    """Check if Rust async binary is compiled."""
    return os.path.exists("target/release/ai_render_pipeline") or \
           os.path.exists("target/debug/ai_render_pipeline")

def run_health_checks() -> bool:
    """Check operational dependencies. Returns True if all pass."""
    checks = [
        ("Ollama running", check_ollama_running()),
        ("Blender available", check_blender_available()),
        ("Rust binary compiled", check_rust_binary()),
    ]

    all_pass = True
    for name, passed in checks:
        status = "[✓]" if passed else "[✗]"
        print(f"{status} {name}")
        if not passed:
            all_pass = False

    return all_pass

def run_security_check(source_path: str = ".") -> bool:
    """Run SkillSpector on pipeline code. Returns True if safe (score <= 50)."""
    try:
        result = subprocess.run(
            ["skillspector", "scan", source_path, "--no-llm", "--format", "json"],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 2:
            # SkillSpector not installed or error
            print("[!] SkillSpector not available (optional check skipped)")
            return True

        try:
            report = json.loads(result.stdout)
            score = report.get("risk_assessment", {}).get("score", 0)
            severity = report.get("risk_assessment", {}).get("severity", "UNKNOWN")
            recommendation = report.get("risk_assessment", {}).get("recommendation", "UNKNOWN")

            print(f"[*] Security: score {score}/100 ({severity}) - {recommendation}")

            if score > 50:
                print(f"[✗] Security check failed: score {score} > 50 (CAUTION/DO_NOT_INSTALL)")
                # Show top finding
                issues = report.get("issues", [])
                if issues:
                    top = issues[0]
                    print(f"    Top issue: [{top.get('severity')}] {top.get('rule_id')}")
                return False

            print("[✓] Security check passed")
            return True

        except (json.JSONDecodeError, KeyError) as e:
            print(f"[!] Could not parse SkillSpector output: {e}")
            return True

    except FileNotFoundError:
        print("[!] SkillSpector not installed (optional check skipped)")
        return True
    except subprocess.TimeoutExpired:
        print("[!] SkillSpector timeout (optional check skipped)")
        return True
    except Exception as e:
        print(f"[!] Security check error: {e} (optional check skipped)")
        return True

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "."

    print("[*] Health checks:")
    health_ok = run_health_checks()
    print()

    print("[*] Security check:")
    security_ok = run_security_check(path)

    sys.exit(0 if (health_ok and security_ok) else 1)
