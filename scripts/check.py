"""Run one CI check, retain its output, and return its actual exit code."""

import argparse
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports/current"
CHECKS = {
    "black": [
        "black",
        "--check",
        "--diff",
        "src",
        "tests",
        "scripts",
        "vulture_whitelist.py",
    ],
    "flake8": ["flake8", "src", "--extend-ignore=CCR001"],
    "complexity": ["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"],
    "pyrefly": ["pyrefly", "check", "--python-interpreter-path", sys.executable],
    "vulture": ["vulture", "src", "vulture_whitelist.py"],
    "bandit": ["bandit", "-r", "src"],
    "pytest": ["pytest", "-q", "--junitxml=reports/current/pytest.xml"],
    "vulture-tests": ["vulture", "src", "tests", "vulture_whitelist.py"],
    "bandit-tests": ["bandit", "-r", "tests", "-c", "bandit-tests.yaml"],
}


def write_report(results):
    lines = [
        "# Фактический отчёт: статический анализ и тесты",
        "",
        f"Python: {platform.python_version()}; платформа: {platform.platform()}.",
        f"Commit: {os.getenv('GITHUB_SHA', 'local')}",
        f"Run: {os.getenv('GITHUB_SERVER_URL', 'https://github.com')}/"
        f"{os.getenv('GITHUB_REPOSITORY', '')}/actions/runs/{os.getenv('GITHUB_RUN_ID', '')}",
        "",
        "| № | Проверка | Код возврата |",
        "|---|---|---|",
    ]
    for i, item in enumerate(results, 1):
        lines.append(f"| {i} | {item['name']} | {item['exit_code']} |")
    lines += [
        "",
        "Проверки выполняются последовательно. Ненулевой код останавливает цепочку.",
        "",
    ]
    for item in results:
        lines += [
            f"## {item['name']}",
            "",
            f"UTC: {item['utc']}",
            "",
            "```text",
            "$ " + item["command"],
            (REPORTS / item["log"]).read_text(encoding="utf-8").replace("```", "`` `"),
            f"Exit code: {item['exit_code']}",
            "```",
            "",
        ]
    (REPORTS / "report.md").write_text("\n".join(lines), encoding="utf-8")


def run(name):
    REPORTS.mkdir(parents=True, exist_ok=True)
    index = REPORTS / "results.json"
    results = (
        []
        if name == "black" or not index.exists()
        else json.loads(index.read_text(encoding="utf-8"))
    )
    expected_index = len(results)
    if expected_index >= len(CHECKS) or list(CHECKS)[expected_index] != name:
        raise RuntimeError("Checks must run in the declared order, starting with black")
    if any(item["exit_code"] != 0 for item in results):
        raise RuntimeError("A previous check failed; fix it and restart from black")
    command = [sys.executable, "-m", *CHECKS[name]]
    result = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"},
    )
    log = f"{expected_index + 1:02d}-{name}.txt"
    (REPORTS / log).write_text(result.stdout, encoding="utf-8")
    print(result.stdout, end="", flush=True)
    results.append(
        {
            "name": name,
            "command": " ".join(command),
            "exit_code": result.returncode,
            "utc": datetime.now(timezone.utc).isoformat(),
            "log": log,
        }
    )
    index.write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_report(results)
    return result.returncode


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("check", choices=[*CHECKS, "all", "publish"])
    name = parser.parse_args().check
    if name == "publish":
        summary = os.getenv("GITHUB_STEP_SUMMARY")
        report = REPORTS / "report.md"
        if summary and report.exists():
            with open(summary, "a", encoding="utf-8") as target:
                target.write(report.read_text(encoding="utf-8"))
        return 0
    if name == "all":
        for check in CHECKS:
            code = run(check)
            if code != 0:
                return code
        return 0
    return run(name)


if __name__ == "__main__":
    raise SystemExit(main())
