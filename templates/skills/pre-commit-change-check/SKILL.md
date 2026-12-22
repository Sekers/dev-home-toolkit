---
name: pre-commit-change-check
description: Check a project change for problems in the change itself and for anything elsewhere in the project that it breaks or leaves wrong. Use when the user, or a rule of theirs, asks for this check before a commit, or when the user asks to check a change for bugs or for issues it causes elsewhere.
---

# Pre-commit change check

Check for bugs in these files before committing, or issues caused elsewhere by these changes. Give
both the same care, as if someone else made the change. When a commit is coming, do this before any
full test run, so a fix doesn't force a second one.

The change is what's about to be committed. With no commit coming, it's everything not committed
yet, unless the user names something else.

1. **The change itself.** Go through the diff and the commit message piece by piece. For each
   piece: what case does it get wrong, miss, or wrongly let through? Does the evidence show exactly
   what each statement says, and no more?
2. **Everything else.** Search the project for what calls, names, counts, or describes what
   changed. What does the change break there, leave wrong, or leave out? Check each place someone
   would look to learn about it, such as help text, docs, and examples.

Don't stop until every piece is checked. Do it yourself: start no built-in review or other agent
unless the user asks. Fix what you find, then check only the fixes and what they touch. Make only
fixes you can confirm, and report the rest. Tell the user about any problem the change didn't
cause, rather than fixing it. If you fix something in a commit the user asked for, or leave a
problem in it, show it and ask before committing. Passing tests isn't this check.

Skip it only when the change can't alter any meaning, such as a typo or a rewrapped line.

## The report

Show the result in this form, with these words: right before you ask to commit, beside your report
of a commit the user asked for, or on its own when no commit is coming.

```markdown
**Pre-commit change check: full**
- The change: <what you fixed, and what you left and why, or "nothing found">
- Everything else: searched for <what>; <the same>
- Not checked: <what, or "nothing">
```

In place of "full", write "fixes only" when this check covered only fixes made since your last
report, or "skipped", with the reason in place of the lines below it. A full check stays "full"
after you check its own fixes. Add "plus a built-in review" or "plus a second agent" when the user
asked for one. Report only a check you did on the change as it now stands.
