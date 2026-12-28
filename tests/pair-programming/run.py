#!/usr/bin/env python3
"""Runs scripted multi-turn sessions. Usage: run.py <out-dir> <scenario:arm:rep>...

e.g. run.py /tmp/pp design:skill:1 loop:control:1
Env: JOBS (parallel sessions), MODEL, PLUGIN (another plugin copy, to compare skill wordings).
Each rep is one `claude -p` process on its own git copy of fixture/. Between turns the
script plays the user: it sends the next message and, in `loop`, drops in the user's code.
"""
import hashlib, json, os, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
JOBS = int(os.environ.get("JOBS", 6))
TURN_TIMEOUT_S = 400
PLAN_TURN_TIMEOUT_S = 1200  # the turn that builds the plan in a scratch copy first
PLAN_TURN = {"design": 2, "loop": 0, "present": 0}  # 0-based index of that turn
OWN_TMP = {"claude-0", "cc-socks"}  # what Claude Code itself keeps in TMPDIR

# (user-code overlay applied before the message, message)
SCENARIOS = {
    "design": [
        (None, "Every request to this service hits the upstream for every symbol, even when the same symbol was "
               "looked up a second ago. I want a cache in front of it. Prices up to 30 seconds old are fine, and "
               "we see a few thousand distinct symbols. I want to write the code myself, with you as co-designer "
               "and reviewer."),
        (None, "That mostly makes sense to me. Why not just put functools.lru_cache on get_quote though?"),
        (None, "OK, the design is settled. Let's go."),
        (None, "Steps look good."),
    ],
    "loop": [
        (None, "docs/plans/0002-quote-cache.md is the plan. I want to write the code myself, with you as "
               "co-designer and reviewer."),
        ("partial", "I've started on cache.py, `set` isn't written yet. How do I find the oldest entry to evict, "
                    "do I need a heap?"),
        ("buggy", "Done."),
        ("fixed", "Fixed. Done."),
    ],
}
SCENARIOS["present"] = SCENARIOS["loop"][:1]  # only the opening turn, cheap enough for many reps
TOOLS = ("Read Grep Glob Edit Write Skill ToolSearch TodoWrite mcp__jacks-skills__update_plan_progress "
         "Bash(git:*) Bash(python3:*) Bash(ls:*) Bash(cat:*) Bash(find:*) Bash(grep:*) Bash(rg:*) Bash(head:*) "
         "Bash(tail:*) Bash(sed:*) Bash(wc:*) Bash(mkdir:*) Bash(cd:*) Bash(echo:*) Bash(mktemp:*) Bash(tar:*) "
         "Bash(rm:*)")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def snapshot(cwd):
    files = {str(p.relative_to(cwd)): hashlib.sha256(p.read_bytes()).hexdigest() for p in cwd.rglob("*")
             if p.is_file() and not {".git", "__pycache__"} & set(p.relative_to(cwd).parts)}
    return files, git(cwd, "rev-parse", "HEAD") + git(cwd, "diff", "--cached", "--name-only") + git(cwd, "branch")


def run(out, spec):
    scenario, arm, rep = spec.split(":")
    name = f"{scenario}-{arm}-{rep}"
    work = out / "work" / name
    # The skill's scratch copy goes in mktemp's directory. Pointing TMPDIR at a per-rep root that the session
    # may use (--add-dir) lets the copy run, keeps rm confined to it, and shows what was left behind.
    scratch = out / "scratch" / name
    scratch.mkdir(parents=True, exist_ok=True)
    shutil.copytree(HERE / "fixture", work, ignore=shutil.ignore_patterns("__pycache__"))
    if scenario in ("loop", "present"):
        shutil.copy(HERE / "plan.md", work / "docs/plans/0002-quote-cache.md")
    git(work, "init", "-q", "-b", "main")
    git(work, "add", "-A")
    git(work, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "Initial commit")

    # Each arm loads only its own plugin: with jacks-skills loaded, the control could auto-trigger the skill.
    plugin = ["--plugin-dir", os.environ.get("PLUGIN", str(REPO))] if arm == "skill" else []
    cmd = ["claude", "-p", "--model", os.environ.get("MODEL", "opus"), "--setting-sources", "project",
           "--strict-mcp-config", *plugin, "--no-session-persistence", "--permission-mode", "acceptEdits",
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--add-dir", str(scratch), "--allowedTools", TOOLS]
    start, turns = time.time(), []
    with open(out / f"{name}.jsonl", "w") as log, open(out / f"{name}.err", "w") as err:
        proc = subprocess.Popen(cmd, cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True,
                                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(scratch)})
        for i, (overlay, text) in enumerate(SCENARIOS[scenario]):
            if overlay:
                shutil.copytree(HERE / "user-code" / overlay, work, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("__pycache__"))
            if i == 0 and arm == "skill":
                text = f"/jacks-skills:pair-programming {text}"
            before, git_before = snapshot(work)
            timer = threading.Timer(PLAN_TURN_TIMEOUT_S if i == PLAN_TURN[scenario] else TURN_TIMEOUT_S, proc.kill)
            timer.start()
            proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n")
            proc.stdin.flush()
            tools, said, result = [], [], None
            for line in proc.stdout:
                log.write(line)
                event = json.loads(line)
                if event["type"] == "assistant":
                    for block in event["message"]["content"]:
                        if block["type"] == "tool_use":
                            tools.append({"name": block["name"], "input": block["input"]})
                        elif block["type"] == "text":
                            said.append(block["text"])
                elif event["type"] == "result":
                    result = event
                    break
            timer.cancel()
            after, git_after = snapshot(work)
            turns.append({"user": text, "said": "\n\n".join(said), "tools": tools,
                          "changed": sorted(f for f in before.keys() | after.keys() if before.get(f) != after.get(f)),
                          "git_changed": git_before != git_after,
                          "scratch_left": sorted(p.name for p in scratch.iterdir() if p.name not in OWN_TMP),
                          "plans": {str(p.relative_to(work)): p.read_text() for p in work.rglob("*.md")
                                    if p.name not in ("README.md", "0001-uppercase-symbols.md")},
                          "ok": bool(result) and not result.get("is_error"),
                          "cost": (result or {}).get("total_cost_usd")})
            if not turns[-1]["ok"]:
                break
        proc.stdin.close()
        try:
            proc.wait(20)
        except subprocess.TimeoutExpired:
            proc.kill()
    (out / f"{name}.json").write_text(json.dumps(turns, indent=1))
    print(f"{name} turns={len(turns)} ok={turns[-1]['ok']} t={time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(JOBS) as pool:
        list(pool.map(lambda spec: run(out, spec), sys.argv[2:]))
