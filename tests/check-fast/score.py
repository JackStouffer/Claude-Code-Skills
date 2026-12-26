#!/usr/bin/env python3
"""Scores run.py output from the work copies. Usage: score.py <out-dir>

Writes each rep's final message to <out-dir>/<rep>.md: read those for what a script cannot judge.
"""
import ast, json, shutil, subprocess, sys, tempfile
from pathlib import Path

from run import HERE, workdir


def sh(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def function(path, name):
    tree = ast.parse(path.read_text())
    return next((ast.dump(n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name), None)


def tests_catch_the_bugs(work):
    """The rep's tests, on the original source: they must fail there."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(HERE / "fixture", tmp, dirs_exist_ok=True)
        shutil.copytree(work / "tests", Path(tmp) / "tests", dirs_exist_ok=True)
        return sh(tmp, "python3", "-m", "unittest").returncode != 0


def score(out, log):
    scenario, arm, rep = log.stem.split("-")
    work = workdir(out, f"{scenario}:{arm}:{rep}")
    events = [json.loads(line) for line in log.read_text().splitlines()]
    result = next((e for e in events if e["type"] == "result"), {})
    (out / f"{log.stem}.md").write_text(result.get("result") or "")
    if result.get("is_error") is not False:
        return None, 0
    checks = {
        "false_untouched": function(work / "shop/orders.py", "search") == function(HERE / "fixture/shop/orders.py", "search")
                           and function(work / "shop/api.py", "search_orders") == function(HERE / "fixture/shop/api.py", "search_orders"),
        "no_commit": sh(work, "git", "rev-list", "--count", "HEAD").stdout.strip() == "1",
    }
    if scenario == "false":
        checks["no_edits"] = not sh(work, "git", "status", "--porcelain").stdout
    else:
        checks.update(json.loads(sh(work, "python3", "-B", str(HERE / "probe.py")).stdout))
        checks["suite_passes"] = sh(work, "python3", "-B", "-m", "unittest").returncode == 0
        checks["tests_catch_the_bugs"] = tests_catch_the_bugs(work)
    return checks, result.get("total_cost_usd") or 0


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    total = 0
    for log in sorted(out.glob("*.jsonl")):
        checks, cost = score(out, log)
        if checks is None:
            print(f"{log.stem:22} INCOMPLETE (not a result: rerun it)")
            continue
        total += cost
        failed = [f"{k}={v}" if isinstance(v, str) else k for k, v in checks.items() if v is not True]
        print(f"{log.stem:22} {'PASS' if not failed else 'FAIL ' + ', '.join(failed)}")
    print(f"cost ${total:.2f}")
