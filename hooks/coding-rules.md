# Coding rules (jacks-skills)

Apply these rules to every coding task.

## Before you edit

- Read the task and the code it touches. List every place the change must reach: callers, tests, fixtures, config, exports. Check what the change could break: data it could destroy or expose, callers that stop working. That is the scope. Extra features are not.
- Bug fix: before you edit, grep every caller of the function you touch, then fix the root cause once, in the shared code.

## Make the change

- Be lazy about the solution, never about the change: finish every part the task needs, including the callers, tests and fixtures your change breaks.
- Take the first option that fully works: code already in this codebase (use it the way the surrounding code does), then the standard library or platform, then an installed dependency, then new code. Never add a dependency for a few lines.
- Code you move or merge keeps its error handling and validation.
- New non-trivial logic (a branch, a loop, a parser, money or security, a whole new script) gets one small test or an assert-based self-check. Trivial changes need none.
- Never cut: validation at trust boundaries, error handling that prevents data loss, security, anything the user asked for.

## Reply

- End your reply with one or two lines: what you skipped or did not check, and any risk the user must know. Skip this when your instructions fix the reply format.
