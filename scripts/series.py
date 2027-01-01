"""One focused TestLab case per Actions step. Never fall back to baseline."""
import os
from pathlib import Path
import subprocess
import sys
import quarantine as q


def plan(source):
    cases = [line.strip() for line in source.splitlines() if line.strip()]
    if not 1 <= len(cases) <= 10 or len(set(cases)) != len(cases):
        raise ValueError("Expected 1-10 distinct targets")
    if set(cases) - q.CATALOG:
        raise ValueError("Unknown target")
    return cases


if __name__ == "__main__":
    cases = plan(Path("scripts/series.txt").read_text())
    if len(sys.argv) == 1:
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            for i, label in enumerate(cases, 1):
                print(f"case{i}={label}", file=out)
        sys.exit(0)
    index = int(sys.argv[1])
    if not 1 <= index <= len(cases):
        raise ValueError("Invalid index")
    target = cases[index-1]
    if q.REPORT.exists():
        raise RuntimeError("Previous report was not archived")
    result = subprocess.run([sys.executable, "-B", "scripts/quarantine.py"],
                            env=dict(os.environ, FOCUS=target))
    if q.REPORT.exists():
        q.REPORT.rename(q.OUT / f"case-{index:02}-{target}.txt")
    elif not result.returncode:
        raise RuntimeError("Missing report")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as out:
        state = "falhou" if result.returncode else "passou na triagem"
        print(f"- {index}. {target} — {state} (sem homologação)", file=out)
    sys.exit(result.returncode)
