#!/usr/bin/env python3
"""Pre-flight security scan with SkillSpector (optional)"""

import subprocess
import json
import sys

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
    sys.exit(0 if run_security_check(path) else 1)
