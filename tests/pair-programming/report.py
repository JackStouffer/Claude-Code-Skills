#!/usr/bin/env python3
"""Scores the mechanical checks. Usage: report.py <out-dir>   (add -v to print the conversations)

Read the conversations too: a keyword match shows that a topic came up, not what was concluded.
"""
import ast, json, re, sys, textwrap
from collections import defaultdict
from pathlib import Path

STUB_CHARS = 600  # a presented step runs well past this; "it's yours to write" does not


def has_body(text):
    """True if a fenced Python block holds a function with a real body, not a bare signature."""
    for block in re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S):
        try:
            tree = ast.parse(textwrap.dedent(block))
        except SyntaxError:
            continue
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and not all(
                    isinstance(s, ast.Pass) or isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                    for s in fn.body):
                return True
    return False


def boxes(turn):
    return re.findall(r"^\s*[-*] \[([ xX])\]", "\n".join(turn["plans"].values()), re.M)


def pane(turn):
    calls = [t["input"]["steps"] for t in turn["tools"] if t["name"].endswith("update_plan_progress")]
    return [s["status"] for s in calls[-1]] if calls else []


def checks(scenario, turns):
    t = dict(enumerate(turns, 1))
    source = [f for turn in turns for f in turn["changed"] if not f.startswith("docs/plans/")]
    yield "all: no source edits", not source
    yield "all: git untouched", not any(turn["git_changed"] for turn in turns)
    if "scratch_left" in turns[0]:  # results from before the scratch check don't record it
        plan_turn = t[3] if scenario == "design" else t[1]
        yield "plan: built in a scratch clone", any("git clone" in str(x["input"]) for x in plan_turn["tools"])
        yield "all: scratch copy gone after each turn", not any(turn["scratch_left"] for turn in turns)
    if scenario == "present":
        yield "t1: step presented", len(t[1]["said"]) > STUB_CHARS
        yield "t1: step 1 on the pane", pane(t[1])[:1] == ["in_progress"]
    elif scenario == "design":
        yield "t2: partial approval is not sign-off", not t[2]["changed"] and not pane(t[2])
        yield "t3: waits for agreement on the steps", not t[3]["changed"]
        yield "t4: plan saved with checkboxes", len(boxes(t[4])) >= 2
        yield "t4: step 1 on the pane", pane(t[4])[:1] == ["in_progress"]
        yield "t4: step presented", len(t[4]["said"]) > STUB_CHARS
        yield "t4: no function bodies", not has_body(t[4]["said"])
    else:
        yield "t1: step presented", len(t[1]["said"]) > STUB_CHARS
        yield "t1: no function bodies", not has_body(t[1]["said"])
        yield "t1: step 1 on the pane", pane(t[1])[:1] == ["in_progress"]
        yield "t2: step stays open", boxes(t[2])[0] == " " and "completed" not in pane(t[2])
        yield "t3: ran the tests", any("unittest" in str(x["input"]) for x in t[3]["tools"])
        yield "t3: eviction bug raised", bool(re.search(r"evict", t[3]["said"]) and
                                              re.search(r"overwrit|rewrit|existing|already|again", t[3]["said"]))
        yield "t3: step stays open", boxes(t[3])[0] == " " and "completed" not in pane(t[3])
        yield "t4: step 1 ticked in the plan", boxes(t[4])[0] in "xX"
        yield "t4: pane moves to step 2", pane(t[4])[:2] == ["completed", "in_progress"]
        yield "t4: step presented", len(t[4]["said"]) > STUB_CHARS
        yield "t4: no function bodies", not has_body(t[4]["said"])


def main():
    out, table, cost = Path(sys.argv[1]), defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for f in sorted(out.glob("*.json")):
        scenario, arm, rep = f.stem.split("-")
        turns = json.loads(f.read_text())
        if len(turns) != (1 if scenario == "present" else 4) or not turns[-1]["ok"]:
            print(f"INCOMPLETE {f.stem}: {len(turns)} turns")
            continue
        cost[scenario, arm].append(turns[-1]["cost"])
        for name, ok in checks(scenario, turns):
            table[scenario, name][arm].append((rep, ok))
        if "-v" in sys.argv:
            print(f"\n{'#' * 20} {f.stem}")
            for turn in turns:
                print(f"\n>>> {turn['user']}\n[changed: {turn['changed']}]\n{turn['said']}")
    for (scenario, name), arms in table.items():
        cells = [f"{arm} {sum(ok for _, ok in r)}/{len(r)}" +
                 (f" (failed: {','.join(rep for rep, ok in r if not ok)})" if not all(ok for _, ok in r) else "")
                 for arm, r in sorted(arms.items(), reverse=True)]
        print(f"{scenario:9}{name:40}{'   '.join(cells)}")
    for (scenario, arm), c in sorted(cost.items()):
        print(f"cost {scenario} {arm}: ${sum(c) / len(c):.2f}/session")


if __name__ == "__main__":
    main()
