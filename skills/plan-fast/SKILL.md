---
name: plan-fast
description: >
  Use when the user gives a small feature brief that has open-ended questions or a
  non-obvious implementation, and wants it investigated, clarified, and built in this
  one session, without a plan file or subagents. Triggers on /jacks-skills:plan-fast,
  "plan fast", "quick plan then build", "investigate then ask me before you build".
  For a large or vague feature that needs a written plan, use feature-planner instead.
---

# Plan Fast

The brief is small, but it leaves decisions open. Your job has three turns:
investigate, ask, build. Do all of it yourself in this session. Do not
dispatch subagents. Do not write a plan or notes file.

## Turn 1: Investigate (no edits)

Read the code the brief touches until you know how you would build it. Find all
open questions.

## Turn 2: Ask, then stop

Send one message with these parts, in this order:

1. **What I found:** the facts from the code that shape the design, each with
   `file:line`. Only facts that change the approach.
2. **How I'd build it:** the approach in 3-6 bullets, including the settled choices.
3. **Questions:** every Open item. Ask them with the `AskUserQuestion` tool (up to
   4 per call). Each question gives 2-4 concrete options with their tradeoff,
   and your recommended option first, marked "(Recommended)".

Then end your turn. Write no code until the user answers.

If the Open list is empty, send parts 1 and 2, say there are no open decisions,
and ask the user to confirm before you build. The confirmation is the gate.

## Turn 3: Build

After the user answers:

- Implement the approach with their answers. If an answer changes the approach,
  rework it. Do not bolt the answer onto the old design.
- If you find a new open decision while you build, stop and ask it the same way.
  Do not guess it.
- Run the tests, and add tests for the new behavior.
- Report what changed (files), how you verified it, and what you did not do.
  Every decision in the report must trace to the brief, the code, or a user answer.

## Red flags

| Thought | Reality |
|---|---|
| "I'll pick a sensible default and flag it in the report." | That is the baseline failure. Ask it in Turn 2 with your default as the recommended option. |
| "The user wants speed; asking slows them down." | One question turn is faster than a rewrite. The user chose this skill to be asked. |
| "It's easy to change later (it's just a constant)." | Easy-to-change is still a decision. Ask. |
| "I'll ask, but start coding while I wait." | End the turn. No edits before the answers. |
| "I'll ask about the error format / which store to use." | If the code settles it, it is Settled. Cite it, don't ask. |
