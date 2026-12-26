# debug

Finds the root cause of a bug, test failure, or unexpected behavior before any fix.

## How the skill works

1. **Root cause.** Read the errors, reproduce, check recent changes, and trace the bad value
   back to its source.
2. **Pattern.** Compare the broken code with similar code that works.
3. **Hypothesis.** Test one hypothesis at a time with the smallest possible change.
4. **Implementation.** Write a failing test, make one fix, and verify it. After three failed
   fixes, stop and question the architecture with the user.

Supporting files cover backward tracing, validation at multiple layers, condition-based
waiting for flaky tests, and a script (`find-polluter.sh`) that finds the test that leaves
files behind.

## Origin

Ported from the `systematic-debugging` skill in
[superpowers](https://github.com/obra/superpowers) at commit `522986d`, by Jesse Vincent, under
the MIT license in `LICENSE`. Changes from upstream:

- The skill is named `debug`.
- The two references to other superpowers skills are replaced with one-line instructions.
- The TypeScript example is a Markdown file, because it imports modules that are not in this
  repo and would fail its lint.
