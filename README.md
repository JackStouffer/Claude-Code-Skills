# Claude Code Skills

These are various skills I've made for my workflow, packaged as a single Claude Code plugin named `jacks-skills`. I don't claim they're the best at what they do, or that they're up to date. Simply that I use them.

Once installed, each skill is invoked under the plugin namespace, e.g. `/jacks-skills:feature-planner`.

## Skills

- `jacks-skills:receiving-feedback`: Verify review feedback against the real sources (code, config, docs) before acting on it, reporting a verdict per claim.
- `jacks-skills:check-fast`: Check feedback adversarially against the real sources, then fix the parts that are true right away, without asking first.
- `jacks-skills:design-concepts`: Generate genuinely divergent UI/UX design options instead of the same idea under different names.
- `jacks-skills:executing-plans`: Execute an already-reviewed implementation plan with todo tracking and per-task verification.
- `jacks-skills:feature-planner`: Write a plan file by breaking down a feature request and then asking a series of questions about the implementation.
- `jacks-skills:plan-fast`: For a small brief with open decisions: investigate the code, ask the open questions before writing any code, then build. All in one session, with no plan file.
- `jacks-skills:pair-programming`: You write the code, and the agent co-designs, breaks the work into steps that it first builds and tests in a scratch clone, answers questions, and reviews each step when you say it is done.
- `jacks-skills:plan-splitter`: Break a large implementation plan into smaller, independently executable sub-plans, each leaving the app in a working, verifiable state.
- `jacks-skills:debug`: Find the root cause of a bug, test failure, or unexpected behavior before proposing a fix. Ported from [superpowers](https://github.com/obra/superpowers).
- `jacks-skills:test-audit`: Find low-value tests (tests no plausible bug would fail), report a verdict per test, and delete, rewrite, or merge them once approved.
- `jacks-skills:over-engineering-review`: Review the branch's changes for complexity that exceeds the requirement, fetching the ticket or doc first and verifying each finding with a fresh `over-engineering-verifier` agent.
- `jacks-skills:fix-merge-conflicts`: Resolve the merge conflicts in the current working tree by combining the intent of both branches — code edits only, no git commands.
- `jacks-skills:merge-back`: Merge a review-board worktree's branch back into the branch it came from, resolve the conflicts, and remove the worktree.
- `jacks-skills:clean-worktrees`: Remove the review-board worktrees and branches left behind by sessions that never ran merge-back, asking before it discards unmerged work.

## Coding rules (hook)

At session start (also after resume, clear and compact) and at the start of every subagent, the plugin adds the rules in `hooks/coding-rules.md` to the context: scope the change before you edit, reuse before you write, keep error handling, test non-trivial logic, and end the reply with what was skipped and any risk. The rules are adapted from [ponytail](https://github.com/DietrichGebert/ponytail); see `THIRD_PARTY_NOTICES.md`.

## Review board (mod)

When `/code-review`, `ce-code-review`, `ce-doc-review`, `ponytail-review` or `ponytail-audit` finishes, its findings appear in a "Review findings" pane. `/review-board` opens the pane by hand, or brings it back after it was closed or hidden. While findings exist, the status line shows their count. Findings last for the session only.

The pane does not take the keyboard by itself. Run `/review-board` to give it the keyboard. The other way is ctrl+x, release, then Tab (in Ghostty, ctrl+Tab switches tabs, so let go of ctrl first). Clicks reach the pane only in fullscreen mode. In the pane, Tab moves between buttons, Enter presses the highlighted one, and Esc returns to the prompt. The arrows scroll the pane, and the left arrow opens the agents view. Each finding has three buttons:

- **Ignore**: removes the finding from the board.
- **receiving-feedback**: starts a fresh background session in a new worktree (see below) that runs `/jacks-skills:receiving-feedback` on the finding. The session is in the agents view (`claude agents`).
- **check-fast**: does the same with `/jacks-skills:check-fast`.

The new session runs `claude-work --bg` if your shell defines `claude-work`, and `claude --bg` if not. It passes on the current session's `--plugin-dir` flags. If the background session does not start, the button starts a background subagent instead: it has its own context and is listed under tasks.

In Ghostty in the terminal, each finding has five buttons: Ignore, then **Run check-fast in Ghostty tab** and **Run receiving-feedback in Ghostty tab**, which open a new Ghostty tab in a new worktree that runs the skill on the finding, then **Run check-fast in bg agent** and **Run receiving-feedback in bg agent**, which start a background session as described above. A rerun of the same review replaces its earlier findings.

Each session or agent that a button starts works in its own git worktree, at `.claude/worktrees/review-<id>`. The worktree is on a new branch, `review/<id>`, made from the current branch and tracking it. The button refuses, with a toast, when no branch is checked out or the working tree has uncommitted or untracked changes, because the worktree starts from the last commit. If `.claude/worktrees/` is not ignored, the button adds it to `.git/info/exclude`. When the work is done, tell the session, or run `/jacks-skills:merge-back` in it. The skill commits the work, merges the current branch in and resolves any conflicts, fast-forwards the current branch, and removes the worktree. If a session ends without merge-back, `/jacks-skills:clean-worktrees` removes its worktree once its work is on the base branch, and asks before it discards work that is not. On desktop, the drafted request runs in the current checkout, with no worktree.

## Plan progress (mod)

When `jacks-skills:executing-plans` starts a plan, or `jacks-skills:pair-programming` has its steps agreed, a "Plan progress" pane opens. The skill sends the plan's steps and their statuses through the plugin's `update_plan_progress` tool. The pane shows a checkmark for done, a spinner for in progress, and an empty box for to do. A progress bar is at the bottom. In the fullscreen terminal and the desktop app, an animated Clawd above the steps types at a laptop while a step is in progress and cheers when the plan is done. `/plan-progress` opens the pane again after it was closed.

## Development

The mod is TypeScript. Run `npm install`, then:

- `npm run types`: loads the plugin once so Claude Code writes its API types to `.claude-plugin/types/`. Run it again after a Claude Code update.
- `npm run check`: type-check, lint, format check, and the mod's tests.
- `npm run format`: apply Prettier.

`npm install` also turns on the `.githooks/pre-commit` hook. It runs `npm run check` when a commit touches the TS code or its tooling, and it rejects the commit if a check fails.

## Install

This repo is a Claude Code plugin marketplace. Add it once, then install the plugin:

```
/plugin marketplace add JackStouffer/Claude-Code-Skills
/plugin install jacks-skills@jacks-skills
```

The `feature-planner` skill's `fp-question-gen` agent and the `over-engineering-review` skill's `over-engineering-verifier` agent ship with the plugin and load automatically — no separate install step.

## Updating

Pull the latest skills straight from git:

```
/plugin marketplace update
/plugin update
```

Because `plugin.json` has no pinned `version`, updates track the repo's latest commit on `main`.
