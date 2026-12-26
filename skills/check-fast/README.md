# check-fast

Takes feedback, checks it adversarially, and fixes the parts that are true, all in one
turn. It is the counterpart of `plan-fast` for feedback, and it replaces
`superpowers:receiving-code-review` in this plugin.

## How the skill works

1. **Check (no edits).** Split the feedback into claims, with the problem and the suggested
   fix as separate claims. Try to refute each one from the code, a search, or a run. Each
   claim ends up true, false, or unproven.
2. **Act.** Fix the true claims at once, without asking for approval. Change nothing for
   false or unproven ones. Ask only when a true claim needs a decision that the code and the
   feedback do not settle.
3. **Report.** One short entry per claim: verdict, evidence, and what changed.

## check-fast or receiving-feedback

`receiving-feedback` does a longer check, writes a report, and stops before any edit. Use it
when you want to decide yourself. Use `check-fast` when you want correct feedback fixed.

The review board has a button for each.

Tests and results: `tests/check-fast/test-scenario.md`.
