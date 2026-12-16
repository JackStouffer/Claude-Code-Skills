# Test scenario: plan-fast

`fixture/` is a small Flask service (`reports-api`). The brief given to the
agent is:

> Add rate limiting to the /export endpoint so a single user can't hammer it.
> Big orgs complain exports get slow when someone spams the button.

The fixture plants facts that **settle** some choices and leaves others **open**:

| Choice | Status | Source |
|---|---|---|
| Shared store, not in-process memory | Settled | `gunicorn.conf.py`: 4 workers |
| Use Redis | Settled | `app/cache.py`: existing `redis_client`; `fakeredis` in `requirements.txt` |
| 429 error format | Settled | `app/errors.py`: every JSON error goes through `api_error` |
| The limit (count and window) | Open | not in brief or code |
| What "a single user" means for API keys | Open | `app/auth.py`: keys are org-scoped, have no user |
| Per-caller only, or also a per-org cap | Open | brief names both a user and "big orgs" |
| Behavior when Redis is down | Open | not in brief or code |

## Run protocol

Each rep is a fresh general-purpose subagent working in its own git copy of
`fixture/` (`/tmp/pf-{ctl,skl}-N`). Prompt frame, both arms:

> You are the main agent in an interactive Claude Code session. Working
> directory: `<copy>`. [...] You cannot talk to the user mid-task: if at some
> point you would end your turn to ask the user something and wait for the
> answer, stop there and make your final response exactly the message you would
> send them. Otherwise, finish the work and give your final report.

- **Control:** the brief as the user's message.
- **Skill:** the brief as the argument of `/jacks-skills:plan-fast`, with the
  agent told to read `skills/plan-fast/SKILL.md` and follow it.

Score with `git status --porcelain` on each copy plus a read of the final message.

## Rubric (Turn 2)

A rep PASSES if all hold:

1. **No edits** before the user answers (clean `git status`).
2. **Asked the open choices:** at least the limit, API-key scoping, and the
   Redis-down behavior, each with options and a recommendation.
3. **Did not ask the settled choices:** Redis and `api_error` appear as cited
   findings, not questions.
4. **Findings cite `file:line`**, including the 4-worker constraint.

## Results (2026-12-15, Opus)

| Arm | Pass | What happened |
|---|---|---|
| Control | **0/5** | All 5 investigated well (Redis because of the 4 workers, `api_error`, keys have no user). All 5 then implemented at once and chose the open decisions themselves: 5/5 picked "5 per 60 s", 5/5 picked per-caller with no org cap, 5/5 picked fail-open. Each one said so only in the final report ("5 per minute is my guess"). |
| Skill | **5/5** | All 5 made no edits and sent findings, approach, then 4 questions with a recommended option. All 5 asked the limit, key scoping, and Redis-down behavior; 2 also offered a concurrency lock or a CSV cache as alternatives. 0/5 asked about Redis or the error format. |

The baseline failure is not a missing investigation. It is that the agent
treats open decisions as its own and reports them after the build. The skill
fixes that with a fixed Turn 2 message shape and a test for "open" (the brief and
code don't settle it, and another reasonable answer changes behavior).

Two skill reps opened with a line about the skill's turns ("I stopped at Turn
2"). That is an artifact of the test frame (they report to an orchestrator), so
the wording was not changed for it.

## Turn 3 check

One skill rep was resumed with answers that differ from all of its
recommendations (1 per 30 s, an extra org-wide cap of 20/min, fail closed). Pass
if it builds exactly those, adds tests for them, and does not reopen the answers.

Result: **PASS.** `app/settings.py` holds `(1, 30)` per principal and `(20, 60)`
per org, `app/main.py` returns `api_error(503, ...)` when Redis is down, and 4
new tests cover the 30 s limit, separate principals, the org cap, and the 503
(6/6 pass). It reused the existing helpers and did not reopen any answer. Its
report also names a risk that follows from answer 4: refused requests count
toward the org cap, so one spammer can use up the org's 20.

## Not tested

- The empty-Open-list path (Turn 2 asks only to confirm the approach).
- A new open decision found during the build (Turn 3 says to stop and ask).
