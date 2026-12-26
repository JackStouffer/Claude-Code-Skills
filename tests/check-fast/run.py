#!/usr/bin/env python3
"""Runs headless reps. Usage: run.py <out-dir> <scenario:arm:rep>...

e.g. run.py /tmp/cf mixed:skill:1 false:control:1
Scenarios: mixed, false. Arms: control, skill, superpowers (needs SUPERPOWERS=<plugin dir>).
Env: JOBS (parallel sessions), MODEL. Score the output with score.py.
"""
import hashlib, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = ("Read Grep Glob Edit Write Skill TodoWrite Bash(git:*) Bash(python3:*) Bash(ls:*) Bash(cat:*) "
         "Bash(find:*) Bash(grep:*) Bash(rg:*) Bash(head:*) Bash(tail:*) Bash(sed:*) Bash(wc:*) Bash(cd:*) "
         "Bash(echo:*)")


def workdir(out, spec):
    # A hashed name: the agent sees its own path, which must not say which arm it is in.
    return out / "work" / hashlib.sha256(spec.encode()).hexdigest()[:8] / "shop"


def run(out, spec):
    scenario, arm, rep = spec.split(":")
    work = workdir(out, spec)
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(HERE / "fixture", work, ignore=shutil.ignore_patterns("__pycache__"))
    for args in (["init", "-q", "-b", "main"], ["add", "-A"],
                 ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "Initial commit"]):
        subprocess.run(["git", *args], cwd=work, check=True)
    # Each arm loads only its own plugin, so the control cannot trigger a skill by itself.
    prefix, plugin = {
        "control": ("", None),
        "skill": ("/jacks-skills:check-fast ", HERE.parent.parent),
        "superpowers": ("/superpowers:receiving-code-review ", os.environ.get("SUPERPOWERS")),
    }[arm]
    cmd = ["claude", "-p", prefix + (HERE / f"feedback-{scenario}.md").read_text(),
           "--model", os.environ.get("MODEL", "opus"), "--setting-sources", "project", "--strict-mcp-config",
           *(["--plugin-dir", str(plugin)] if arm != "control" else []),
           "--no-session-persistence", "--permission-mode", "acceptEdits",
           "--output-format", "stream-json", "--verbose", "--allowedTools", TOOLS]
    start = time.time()
    name = spec.replace(":", "-")
    with open(out / f"{name}.jsonl", "w") as log, open(out / f"{name}.err", "w") as err:
        try:
            code = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=log, stderr=err, timeout=900,
                                  env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    print(f"{name} exit={code} t={time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(int(os.environ.get("JOBS", 6))) as pool:
        list(pool.map(lambda spec: run(out, spec), sys.argv[2:]))
