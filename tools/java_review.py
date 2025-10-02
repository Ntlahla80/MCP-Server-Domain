import subprocess
from typing import Tuple, List, Dict

def run_checkstyle_and_summarize(code: str) -> Tuple[str, List[Dict[str, str]]]:
    """
    Run Checkstyle on given Java code.
    Requires checkstyle installed (`brew install checkstyle` or jar).
    """
    try:
        with open("Temp.java", "w", encoding="utf-8") as f:
            f.write(code)

        # Assumes checkstyle is available in PATH
        result = subprocess.run(
            ["checkstyle", "-f", "xml", "Temp.java"],
            capture_output=True,
            text=True,
        )

        if result.returncode not in (0, 1):  # 0=ok, 1=issues
            return "Checkstyle failed to run", []

        issues = []
        for line in result.stdout.splitlines():
            if "error" in line or "warning" in line:
                issues.append({"message": line.strip()})

        summary = f"Checkstyle found {len(issues)} issue(s)." if issues else "No issues found."
        return summary, issues

    except Exception as e:
        return f"Error running Checkstyle: {e}", []
