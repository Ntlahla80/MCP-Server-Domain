import subprocess
from typing import Tuple, List, Dict

def run_eslint_and_summarize(code: str) -> Tuple[str, List[Dict[str, str]]]:
    """
    Run ESLint on the given JavaScript code and return summary + issues.
    Requires ESLint installed globally or in project.
    """
    try:
        # Save code to temp file
        with open("temp.js", "w", encoding="utf-8") as f:
            f.write(code)

        # Run eslint (assumes eslint installed)
        result = subprocess.run(
            ["eslint", "--format", "json", "temp.js"],
            capture_output=True,
            text=True,
        )

        if result.returncode not in (0, 1):  # 0=ok, 1=issues
            return "ESLint failed to run", []

        reports = eval(result.stdout) if result.stdout else []
        issues = []
        for rep in reports:
            for msg in rep.get("messages", []):
                issues.append({
                    "line": msg.get("line"),
                    "message": msg.get("message"),
                    "rule": msg.get("ruleId"),
                    "severity": msg.get("severity")
                })

        summary = f"ESLint found {len(issues)} issue(s)." if issues else "No issues found."
        return summary, issues

    except Exception as e:
        return f"Error running ESLint: {e}", []
