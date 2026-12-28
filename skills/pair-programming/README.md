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
to you. The one file it maintains is the plan document. To check the plan, it
also builds it in a scratch clone outside the repo, which it deletes.

1. **Settle the design.** Start from a plan file or a rough sketch. For a
   sketch, the agent reads the code, asks only the questions that would change
   the design, and proposes one with its best alternative. You critique it until
   you say it is settled.
2. **Break it into steps.** Each step is one coherent change that leaves the
   project building and has a concrete check. Risky steps come early. Steps that
   began as a sketch are saved to a Markdown plan, so a later session can resume.
   Before you see the list, the agent checks it in a scratch copy:
   - It clones the repo into a temporary directory, copies your uncommitted
     work in, and reads the repo's rules (CLAUDE.md, lint and CI config). The
     clone has its own git config and hooks, so setup there can't change your
     repo.
   - It builds every step there, with its tests, and runs the build, the step's
     check and the tests after each one, then everything the repo requires
     before a commit. It doesn't start containers or other services, because
     they could clash with yours, and lists those checks as not run.
   - Whatever fails changes the plan. A change to the settled design goes back
     to you first.
   - It tells you what the run checked and changed, and what it couldn't run. It
     doesn't show you the scratch code, and it deletes the clone before every
     reply, making a fresh one for each re-check.
   - If your permission mode asks before each edit, approving those edits shows
     you the scratch code. Auto mode doesn't ask.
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
