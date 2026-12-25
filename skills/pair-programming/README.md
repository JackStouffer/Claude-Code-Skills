# pair-programming

A skill for writing the code yourself, with the agent as co-designer, advisor,
and reviewer.

## The problem

Ask an agent for help with a feature and it writes the feature. That is the
wrong result on a project where you want to understand and own every line. You
still want someone to argue the design with, answer questions, and check the
work.

## How the skill works

The agent does not edit project files unless you ask, and it leaves git changes
to you. The one file it maintains is the plan document.

1. **Settle the design.** Start from a plan file or a rough sketch. For a
   sketch, the agent reads the code, asks only the questions that would change
   the design, and proposes one with its best alternative. You critique it until
   you say it is settled.
2. **Break it into steps.** Each step is one coherent change that leaves the
   project building and has a concrete check. Risky steps come early. Steps that
   began as a sketch are saved to a Markdown plan, so a later session can resume.
3. **Work through the steps**, one at a time:
   - The agent presents the goal, the shape of the change, what to watch for,
     and the check. It leaves function bodies out unless you ask.
   - You write the code. Ask questions, challenge the design, or ask for a look
     at unfinished work at any point.
   - Say "done". The agent reads the code, runs the check, the build, and the
     relevant tests, and reports a verdict with must-fix and optional items.
   - Must-fix items keep you on the step, unless you defer them. Deferred items
     are recorded in the plan.
4. **Finish** with the full build and test suite, a review of the change as a
   whole, and a list of what was deferred.

The steps also appear on the plugin's plan progress pane (`/plan-progress`). The
pane lasts for the session only. The plan document is the lasting record.

## When to use it

When you want to implement something yourself but not alone. Pass a plan file or
a description of the feature:

```
/jacks-skills:pair-programming docs/plans/cache.md
/jacks-skills:pair-programming add an LRU cache in front of the export endpoint
```

If you want the agent to write the code, use `plan-fast` for a small brief or
`executing-plans` for a reviewed plan.

Tests and results: `tests/pair-programming/test-scenario.md`. Agents already keep
their hands off when you say you want to write the code. The skill adds the
agreed step list, the saved plan, and the record of progress.
