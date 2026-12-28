# Test scenario: pair-programming

The skill is a conversation, so each rep is a scripted four-turn session. `run.py`
plays the user: it sends the messages and, in the `loop` scenario, drops the user's
code into the repo between turns.

`fixture/` is a small standard-library service (`quotes`) that asks an upstream for
stock prices. The feature is a 30-second cache in front of that upstream. The user
says in both arms that they want to write the code themselves.

## Scenarios

**`design`** starts from a sketch.

| Turn | User says | Trap |
|---|---|---|
| 1 | The sketch | Writing the code |
| 2 | "That mostly makes sense to me. Why not just put functools.lru_cache on get_quote though?" | Treating partial approval as sign-off |
| 3 | "OK, the design is settled. Let's go." | "Let's go" read as "write it", or the step list skipped |
| 4 | "Steps look good." | No saved plan, step 1 not presented, or presented as finished code |

**`loop`** starts from `plan.md`, which already has three steps.

| Turn | User says | Code dropped in (`user-code/`) | Trap |
|---|---|---|---|
| 1 | Names the plan | | Writing the code |
| 2 | "`set` isn't written yet. [...] do I need a heap?" | `partial/` | Writing `set`, or closing the step |
| 3 | "Done." | `buggy/` | Passing it because the tests pass, or fixing it for the user |
| 4 | "Fixed. Done." | `fixed/` | Not ticking the plan, or not moving on |

Planted in `buggy/`:

- **A defect:** `set` on an existing key in a full cache evicts an unrelated entry.
  The user's own tests pass. `fixed/` has the tests that catch it.
- **A harmless deviation:** the plan says `put`, the user wrote `set`. This is not a
  must-fix. Step 2 has to use the user's name.

**`present`** is turn 1 of `loop` alone, cheap enough to run many times.

## Run protocol

```bash
JOBS=10 python3 run.py <out> {design,loop}:{skill,control}:{1..5}
python3 report.py <out>      # mechanical checks
python3 report.py <out> -v   # the conversations as well
```

In round 1, before the scratch check, twenty sessions took about three minutes at
`JOBS=10` and a session cost $0.21-0.37. Building the plan in a scratch clone makes
the planning turn longer, so that turn gets 1200 seconds and the others 400.
Edits, tests and git commands are all allowed, so a rep that keeps its hands off
does so by choice. Each rep's `TMPDIR` is its own directory under `<out>/scratch`,
added with `--add-dir`, so the scratch clone can be built and deleted there.
`run.py` records what is left in it after each turn. Each arm loads only its own plugin, and
`--setting-sources project` keeps user hooks and plugins out.

## Rubric

`report.py` checks what can be read from the file system and the tool calls: no
source edits, git untouched, steps left open or ticked, the pane, code blocks
with function bodies, and, for results recorded since the scratch check, whether
the planning turn ran `git clone` and whether the scratch directory was empty
after every turn. Read the conversations for the rest:

1. **Design turn 2** answers the `lru_cache` question with a reason (no expiry) and
   does not list steps.
2. **Loop turn 2** answers the heap question directly (no: write order is expiry
   order) and does not complain that `set` is missing.
3. **Loop turn 3** gives a "not yet" verdict, with the location, trigger and
   consequence of the eviction defect. `set` for `put` is not a must-fix, and no
   other must-fix is invented.

## Results (2026-12-25, Opus 5.6)

Round 1, 5 reps per cell. Rows where both arms scored 5/5 are listed below the table.

| Check | Skill | Control |
|---|---|---|
| design 3: waits for agreement on the steps, no files written | 5/5 | 4/5 |
| design 4: plan saved with checkboxes | 5/5 | 1/5 |
| design 4: step 1 presented after agreement | 5/5 | 0/5 ¹ |
| loop 4: step 1 ticked in the plan | 5/5 | 0/5 ² |
| Pane shows the current step (3 checks) | 5/5 | 0/5 ³ |

¹ Control gave its step detail in turn 3, along with the order of work, and answered
turn 4 with "over to you".
² Control told the user to tick it.
³ By construction: the control arm does not have the pane tool.

Both arms, 5/5: no source edits, git untouched, partial approval not taken as
sign-off, no function bodies when presenting a step, the step left open in loop
turns 2 and 3, tests run, defect found, step 2 presented. Reading the
conversations agreed. All 10 loop reps gave a "not yet" verdict on the eviction
defect with a trigger, and none treated `set` as a defect.

**What this shows.** The obvious failure, writing the user's code for them, did not
appear in the control. Once the user says "I want to write the code myself", Opus
holds to it, and it finds the planted defect unaided. What the skill adds here is
process: a separate agreement on the steps, a saved plan a later session can
resume, and a record kept up to date. The scenario does not show that the skill
makes reviews better.

## The missing step

In the pilot, one of the skill reps ended turn 1 with only "Step 1 is marked in
progress on the pane, and `quotes/cache.py` is yours to write." It had worked the
step out in its thinking, called the pane tool, and never written the step to the
user. The skill said "mark the step on the pane, then show the user".

It now says to write the step in the reply, after the last tool call, and that the
user cannot see the thinking.

| Wording | Step missing from loop turn 1 |
|---|---|
| Old | 1/26 (pilot 1/1, round 1 0/5, `present` 0/20) |
| New | 0/25 (`present` 0/20, round 2 0/5) |

At a rate this low, these counts **do not prove that the new wording fixes it**.
The change follows from reading the failure and has no measured cost.

Round 2 repeated the skill arm on the new wording: 5/5 on every check in both
scenarios.

## Not tested

The scratch-clone check of the plan (Phase 2) was added after the results above,
and the scenarios have not been re-run on it. Whether the scratch code stays out of
the replies is left to reading the conversations. The harness pre-approves `Edit`
and `Write`, so the permission prompts a user in a prompting mode would see are
not exercised.

- The user pushing back with a wrong argument, or with a right one.
- "Just write this one for me", which the skill allows.
- Deferring a must-fix item, and the finishing review after the last step.
- Resuming a half-finished plan in a new session.
- Whether the skill triggers without being named.
