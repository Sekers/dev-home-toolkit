---
name: pre-commit-change-check
description: Check a project change for bugs, for untrue comments, docs, or help text, and for anything it breaks elsewhere in the project, and fix what can be confirmed. Use when the user, or a rule of theirs, asks for this check before a commit, or when the user asks to check a change for bugs or for issues it causes elsewhere.
---

# Pre-commit change check

Check for bugs in these files before committing, or issues caused elsewhere by these changes. Give
both the same care, as if someone else made the change. Make it a pass of its own, after the work
and its lint are done. When a commit is coming, do this before any full test run, so a fix doesn't
force a second one.

- **The change** is what's about to be committed, and its commit message if it already has one. With
  no commit coming, it's everything not committed yet, new files included, unless the user names
  something else. When you've only made fixes since your last report, it's just those fixes and the
  commit message, if there is one.
- **Code** includes a settings file that a program reads; to run one, have that program load it.
- **Skip this check** only when the change can't alter any meaning, such as a typo or a rewrapped
  line.

Do it yourself: start no built-in review or other agent unless the user asks. Don't stop until every
piece is checked. Passing tests or lint isn't this check.

1. **The change itself.** Go through all of the change, uncut, piece by piece. For each piece: what
   case does it get wrong, miss, or wrongly let through?
2. **The changed code, run.** Rereading code doesn't show every case it gets wrong, so also run what
   changed on a few cases its tests leave out, such as malformed, empty, missing, or repeated input,
   from one throwaway script. When it can't run here, or could touch anything real, such as a live
   system or the user's files, only read it.
3. **Everything else.** Search the project for what calls, names, counts, or describes what
   changed. What does the change break there, leave wrong, or leave out? Check each place someone
   would look to learn about it, such as help text, docs, and examples.
4. **The fixes.** Fix what you can confirm, and report the rest. Tell the user about any problem the
   change didn't cause, rather than fixing it. Check only the fixes and what they touch, and run
   fixed code again.
5. **The wording, last.** Once the rest is checked and fixed, go over the wording alone: every
   statement in the whole change, code comments and help text included, and in the text around it,
   as if someone else had written it. For each: does the evidence, what you saw the code do
   included, show exactly what it says, and no more? Does the code as it now stands make it untrue?
   If you fixed code, also search the project for anything that describes what you fixed. Fix what
   you find as in step 4, and if that changes code, repeat this step for what it changed. Then
   delete the throwaway script.

If you fix something in a commit the user asked for, or leave a problem in it, show it and ask
before committing.

## The report

Show the result in this form, with these words: right before you ask to commit, beside your report
of a commit the user asked for, or on its own when no commit is coming.

```markdown
**Pre-commit change check: full**
- The change: went through <which files> piece by piece; <what you fixed, and what you left and why, or "nothing found">
- Code run: <the cases you ran the changed code on>; <the same>, or "only read, because <why>", or "no code changed"
- Everything else: searched for <what>; <the same>
- The wording, last: compared each statement in <which files, and the commit message if there already was one> with <what>; <the same>
- Not checked: <what, or "nothing">
```

In place of "full", write "fixes only" when the change was just fixes made since your last report,
or "skipped", with the reason in place of the lines below it. A full check stays "full" after you
check its own fixes. Add "plus a built-in review" or "plus a second agent" when the user asked for
one. Report only a check you did on the change as it now stands.
