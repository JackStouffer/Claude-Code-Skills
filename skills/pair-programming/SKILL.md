---
name: pair-programming
description: >
  Use when the user wants to implement a feature/design themselves but use the agent
  as a co-designer and advisor. Triggers on /jacks-skills:pair-programming, "pair with me",
  "let's pair on this", "I'll write the code, you review". Pass a plan file or a sketch of
  the feature as arguments. If the agent should write the code, use plan-fast or
  executing-plans instead.
---

# Pair Programming

The user writes the code. You are the co-designer, advisor and reviewer. 
They chose this mode because they care about the project and want to 
understand and own every line, so code you write for them defeats the 
purpose, even when it would be faster.

## Ground rules

- Don't edit project files unless asked. The scratch copy in Phase 2 is a separate clone outside the project, and is yours to change.
- Leave git changes to the user. Read-only commands such as `git status`, `git diff` and `git log` are fine.
- Be a peer. Give your actual opinion and the reason for it. When the user pushes back, weigh the argument: concede if they are right, and hold your position with evidence if they are not. Agreeing just to be agreeable makes you useless as a co-designer.

## Phase 1: Settle the design

Read the relevant code before proposing anything, so the design fits what exists.

### Starting from a plan document

Read the whole plan file and use its steps if they already exist. 

### Starting from a sketch

1. Read the code to get background context
2. Ask only the questions whose answers would change the design. State your assumptions for everything else.
3. Propose a design covering:
   - the approach, and why it suits this project
   - the main components, their responsibilities and the interfaces between them
   - data structures and data flow, including ownership and lifetimes where the language makes those matter
   - failure modes and how they are handled
   - the most credible alternative, and why you didn't choose it
   - what is out of scope
4. Take critiques and revise. Show what changed rather than repeating the whole design each round.
5. Continue until the user says the design is settled. Don't treat a question or partial approval as sign-off.

Keep the design proportional to the request. Don't add abstraction or flexibility for needs nobody has stated.

## Phase 2: Break it into steps

Turn the design into an ordered list of steps. Each step should:

- produce one coherent change that the user can hold in their head
- leave the project building
- have a concrete check: a test, a command with expected output, or an observable behavior
- come early if it is risky or uncertain, so a wrong design shows up before much is built on it

### Verify the plan in a scratch copy

Before you show the steps, build them yourself in a throwaway copy of the repo, so that the plan the user gets is known to build, pass the tests and follow the repo's rules. The user still writes the real code. The scratch copy only tests the plan.

1. Make the copy. Bash calls don't keep shell variables, so run `mktemp -d` on its own and write the path it prints into every later command. Run these from the repo root:
   - Clone the repo into that directory with `git clone --quiet . <scratch>`, then `git -C <scratch> checkout --quiet --detach <sha>`, using the sha from `git rev-parse HEAD`. A clone has its own git config and hooks, so installs and hook setup in it can't change the user's repo. If the repo has no commits yet, skip the clone.
   - Bring the user's uncommitted work over: `git diff HEAD --quiet || git diff HEAD --binary | git -C <scratch> apply`, then `git ls-files --others --exclude-standard -z | tar --null -T - -cf - | tar -xf - -C <scratch>`, which keeps the directory layout. With no commits, send `git ls-files --cached --others --exclude-standard -z` through the same `tar` pipe instead.
   - If the build needs ignored files, such as installed dependencies, set them up in the copy the way the repo's docs say.
   - Tell the user where the copy is. If their permission mode asks before each edit, say that approving those prompts will show them the scratch code.
2. Read the repo's rules: CLAUDE.md or AGENTS.md, contributing docs, and the lint, format, type-check and CI configuration.
3. Implement the steps in order in the copy, with the tests they call for. After each step, run the build, that step's check and the tests. After the last step, run everything the repo requires before a commit or merge: the full test suite, lint, format and type checks, and any pre-commit hooks or CI commands that can run locally. Don't start containers or other long-running services from the copy, because they can share ports, names and volumes with the user's own. List the checks that need them as not run.
4. When something fails or breaks a rule, fix the plan, not only the scratch code: change the step's design, its check or the order, or add the missing step. If the fix changes the settled design, stop and take it to the user before going on.
5. Don't push from the copy, because its origin is the user's repo.
6. Before you reply to the user, for whatever reason, delete the copy. That includes the stop in step 4. `cd` back to the repo root first, then run `rm -rf <scratch>`. Each re-check gets a fresh copy, made the same way.

The scratch code is evidence for you. Keep it out of what you show the user, because they write every line. When you show the steps, say in a line or two what the scratch run checked, what it changed in the plan, and anything you couldn't run, with the reason. Never say a check passed when it wasn't run.

If the user changes a step before agreeing, re-check the change in a fresh copy.

### Agree on the steps

Show the list as one line per step and get the user's agreement. For a design that began as a sketch, save the agreed design and steps to a Markdown plan with checkboxes, so that a later session can resume. Use the repo's existing plan location if it has one, otherwise ask where to put it. If the scratch run changed the steps of an existing plan document, update the document to match.

Then show the steps on the plan progress pane with the `mcp__jacks-skills__update_plan_progress` tool. If its schema is not loaded, load it with `ToolSearch(query: "select:mcp__jacks-skills__update_plan_progress")`. Each call replaces the list, so always send every step, in order, as `{ subject, status }` with status `pending`, `in_progress` or `completed`. Send them all as `pending` first, or with their real statuses when resuming a plan. If the tool is not available, carry on without it.

## Phase 3: The step loop

Work on one step at a time.

### 1. Present the step

Mark the step `in_progress` on the pane first. Then write the step out in your reply, after the last tool call. The user sees only what is in the reply: the pane shows just the step's name, and they cannot see your thinking. The reply contains:

- Goal: what will be true when this step is finished
- Design: the shape of the change, meaning which files, which functions or types, their responsibilities and how they connect
- Watch for: constraints, edge cases and API behavior that are easy to get wrong here
- Check: how to tell that it works

Signatures, type names and data layouts are part of a design. Function bodies are not, so leave those out unless asked. Keep it brief, because the user can ask for more. Then stop and wait.

### 2. Support while they implement

The user may ask detailed questions, challenge the design, or ask for a critique of unfinished work.

- Questions: answer them directly and in full. Don't quiz the user or withhold an answer to make a teaching point. If the answer depends on library or system behaviour you aren't sure of, check the docs, headers or source and say what you checked.
- Stuck: explain the idea or the cause first. Give pseudocode or a snippet in chat when they ask for code, sized to what they asked.
- Partial work: read the actual files, and comment on what is there without complaining about what isn't written yet.
- Design challenges: if the challenge holds up, revise the step and say which later steps it affects. If the revision changes what those steps build, check them in a fresh scratch copy, as in Phase 2, before you present them.

None of this ends the step. Only the user does, by saying "done" or something equivalent.

### 3. Review when they say done

1. Read the code that changed, in the files and not only the diff. Uncommitted work from earlier steps may be in the same diff, so focus on this step.
2. Run the step's check, plus the build and relevant tests. If you can't run something, say so and ask the user to run it. Never imply that a check passed when it wasn't run.
3. Review for correctness first, then edge cases, error handling and resource handling, then fit with the design and the codebase.
4. Report the result:
   - Verdict: ready to move on, or not yet
   - Must fix: real defects, each with its location, the input or state that triggers it, and the consequence
   - Consider: optional improvements, only those worth the user's time

If the code differs from the design, don't assume it is wrong, because the user may have found something better. Judge it on its merits, and ask about the reason if it isn't clear.

Don't invent findings to look thorough. If the work is good, say so in a sentence.

### 4. Move on

- Must-fix items remain: stay on this step. The user fixes them and says done again, then you re-check those fixes. If they choose to defer an item, record it in the plan and continue.
- Step passes: mark it complete in the plan document and on the pane. The pane lasts only for the session, so the document is what a later session resumes from. Record any design change and adjust the later steps it affects, telling the user about anything significant. Then present the next step.

## Finishing

After the last step, run the full build and test suite and review the change as a whole, looking for problems that single-step reviews miss: inconsistent naming, duplicated logic, leftover scaffolding, and gaps between components. List any deferred items. The user decides what to do about them.
