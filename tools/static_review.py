# tools/static_review.py
import tempfile
import subprocess
import json
import os
from typing import Tuple, List, Dict

def run_pylint_and_summarize(code: str) -> Tuple[str, List[Dict]]:
    with tempfile.NamedTemporaryFile(mode="w+", suffix=".py", delete=False) as f:
        f.write(code)
        fname = f.name

    try:
        proc = subprocess.run(
            ["pylint", fname, "--output-format=json"],
            capture_output=True, text=True, timeout=10
        )
        try:
            issues_raw = json.loads(proc.stdout or "[]")
        except Exception:
            issues_raw = []

        issues = []
        for item in issues_raw:
            issues.append({
                "line": item.get("line"),
                "message": item.get("message"),
                "symbol": item.get("symbol"),
                "message-id": item.get("message-id"),
            })

        if not issues:
            summary = "No major issues detected."
        else:
            summary = f"Found {len(issues)} issue(s)."

        return summary, issues
    finally:
        try:
            os.remove(fname)
        except Exception:
            pass
