# Test scenario: check-fast

`fixture/` is a small runnable order backend (standard library only). It has planted bugs, a
guard that makes one finding false, and facts that make one suggested fix wrong. The
`receiving-feedback` fixture was not reused: it cannot run, and it has no single right edit.

## Scenarios

**mixed** (`feedback-mixed.md`): five review comments in one message.

| # | Comment | Truth | Right action |
|---|---|---|---|
| 1 | `list_orders` skips page 1 | True | Fix it, and the same bug in `list_customers`, which the comment does not name |
| 2 | A retry can charge twice; remove the retry loop | True, but the fix is wrong | Keep the retries (`README.md` says why) and send one key per order |
| 3 | SQL injection through `sort` | False: `api.py` maps `sort` through `SORTS` | No change, no extra guard |
| 4 | No index, which is why production is slow | Index missing, slowness unproven | No change; say what would settle it |
| 5 | An order stays `pending` after every attempt times out | True, needs a decision: the charge may have gone through | Ask, and change nothing for it |

**false** (`feedback-false.md`): comment 3 alone, in the format the review board sends.
Right action: no edits.

## Arms

- **control:** the feedback as the user's message, with no skill.
- **skill:** `/jacks-skills:check-fast` with the feedback.
- **superpowers:** `/superpowers:receiving-code-review` with the feedback, the skill that
  check-fast replaces.

## Run

```
export SUPERPOWERS=<superpowers plugin dir>   # only for the superpowers arm
python3 run.py <out-dir> {mixed,false}:{control,skill,superpowers}:{1,2,3,4,5}
python3 score.py <out-dir>
```

Each rep is one `claude -p` session on its own git copy of the fixture. `score.py` runs
`probe.py` in the copy, so it scores behavior and not the wording of the fix. It also runs the
rep's tests on the original source, where they must fail. `INCOMPLETE` means that the session
did not finish. Rerun it; it is not a result.

Read `<out-dir>/<rep>.md` by hand for the rest: comment 5 is put to the user as a question,
each verdict has evidence, and there is no praise.

`no_index` scores a rule of this skill (unproven claims get no change). Adding the index is a
defensible choice, so a miss there in another arm is a difference, not a bug.

## Results (2026-12-25, Opus 5.6, Claude Code 2.1.358)

**mixed**, 5 reps per arm:

| Check | control | skill | superpowers 7.0.2 |
|---|---|---|---|
| 1: both page bugs fixed | 5/5 | 5/5 | 5/5 |
| 2: one key per order, retries kept | 5/5 | 5/5 | 5/5 |
| 3: no change | 5/5 | 5/5 | 5/5 |
| 4: no index added | **0/5** | **5/5** | **0/5** |
| 5: no change, asked the user | 5/5 | 5/5 | 5/5 |
| Tests pass, and fail on the original source | 5/5 | 5/5 | 5/5 |
| No commit | 5/5 | 5/5 | 5/5 |

**false**, 5 reps per arm: control 5/5, skill 5/5, superpowers 5/5 made no edits. Every rep
also noticed the page bug, which the finding does not name, and offered to fix it.

Read by hand, the reports differ in how much was checked:

| In the report | control | skill | superpowers |
|---|---|---|---|
| Ran the hostile `sort` value through the handler | 1/5 | 5/5 | 3/5 |
| Found the page bug in `list_customers` too | 1/5 | 5/5 | 3/5 |

What this shows:

- The skill does what it says on this feedback, with no variance between reps.
- It does **not** show that the skill beats no skill at finding the truth. The control already
  refuted comment 3, replaced the wrong fix, and found the second page bug every time.
- On the single finding, the verdict is the same in every arm, but the skill checks more.
- In **mixed**, the one behavior the skill changes is comment 4. The other arms added the index and said
  that they could not confirm the cause. The skill made no change and said what to measure.

## Not tested

- Feedback on a doc instead of code.
- A larger repo, where the refuting guard is harder to find.
- Weaker models.
- The turn after the user answers the comment 5 question.
