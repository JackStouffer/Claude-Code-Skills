---
name: check-fast
description: >
  Use when the user gives feedback on code or a doc (review findings, PR comments, a bug
  claim) and wants the correct parts fixed right away in this session. Checks each claim
  adversarially against the real sources, then fixes what is true without asking first.
  Triggers on /jacks-skills:check-fast, "check fast", "check this and fix it", "fix this if
  it's real". For a verdict report with no edits, use receiving-feedback instead.
---

# Check Fast

`$ARGUMENTS` is the feedback. Check it, then act on it, in one turn. Do all of it yourself
in this session. Do not dispatch subagents. Do not write a report file. If you cannot tell
what the feedback is about, ask before you check anything.

## Step 1: Check (no edits)

Split the feedback into separate claims. The problem and the suggested fix are always two
claims: a real problem often comes with a wrong fix.

For each claim, try to refute it:

- Read the code around the cited line, its callers, and its config. Cite only what you read
  in this session.
- Look for what would make the claim false: a guard elsewhere, an input that cannot occur, an
  overridden default, a test or comment that shows the behavior is intended.
- For "nothing does X", search the whole repo.
- When a quick run or a failing test can settle it, do that instead of reasoning about it.

Then give each claim one verdict:

- **True:** a source or a run shows the problem occurs here.
- **False:** a source or a run contradicts it.
- **Unproven:** you found neither. Do not treat it as true.

## Step 2: Act

- **True:** fix it now. Do not ask for approval. Fix the root cause, including other places
  with the same defect. If the suggested fix is wrong or larger than the problem needs, make
  the right one.
- **False:** change nothing for it. Do not add a "harmless" guard to satisfy the reviewer.
- **Unproven:** change nothing for it. Say what would settle it.

Stop and ask only when a true claim needs a decision that the code and the feedback do not
settle, such as a product behavior, or when the fix would undo a choice the user made on
purpose. Fix the other true claims first, unless they depend on the answer.

For a behavior bug, add a test that fails without the fix. Run the tests that cover the
change. Do not commit unless the user asks.

## Step 3: Report

Keep it short. For each claim, give the verdict, the evidence (`file:line` or the run), and
what you changed or why you changed nothing. Then give the test result. Do not thank or
praise the reviewer.
