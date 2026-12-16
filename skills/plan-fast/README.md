# plan-fast

A one-session version of `feature-planner` for small briefs that leave a few
decisions open. It has no subagents and no plan file.

## The problem

Given a small brief, an agent usually reads the code well and then builds at
once. Any open decisions, such as a limit, a scope, or what happens on failure,
it picks itself and reports only after the code is written. The user then reads
"5 per minute is my guess" after the build, and a different answer means a
rewrite.

## How the skill works

1. **Investigate (no edits).** Read the code the brief touches. Sort each choice
   into *settled* (the brief or the code decides it, with a cited source) or
   *open* (nothing decides it, and another reasonable answer changes behavior).
2. **Ask, then stop.** Send one message: findings with `file:line`, the planned
   approach, then each open choice as a question with options and a
   recommendation (`AskUserQuestion`). Write no code until the user answers. If
   nothing is open, ask the user to confirm the approach.
3. **Build.** Implement with the answers, test, and report. A new open decision
   found during the build is asked the same way.

Tests and results: `tests/plan-fast/test-scenario.md`. Without the skill, 0/5
runs asked before building. With it, 5/5 did.
