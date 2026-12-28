# 0013: Telling a session its skill changed

**Built:** yes.

**Decision:** setup stamps each skill with a fingerprint of the text agents read from it, its
`SKILL.md` and its other Markdown files: `s`, then the first 12 hex digits of a SHA-256 of that
text with this PC's paths filled in, `SKILL.md` first, then each other file by its path in the
skill's folder. It's written into the skill's own commands as `--skill <name> --stamp <stamp>`.
A skill with no other Markdown file has the stamp of its `SKILL.md` alone. Setup reads all of a
skill's text once, takes the stamp from it, and only then writes the skill's generated copy.
`prepare.py` and `facts.py` compare the stamp they're given with the one in that copy's
`SKILL.md`. When they differ, `prepare.py` prints a `RELOAD` line, and `facts.py` an error, saying
the session's steps are out of date and to ask the end user to run the skill's command again.
Neither prints any facts then, so the old steps can't carry on. Changed by the developer on
2026-11-19 (the `s`), 2026-12-20 (the skill's other Markdown files,
[0104: The handoff skill's steps file](0104-the-handoff-skills-steps-file.md)), and 2026-12-28
(one read of the text).

**The problem:** an agent keeps the text of a skill it has loaded. When an update changes the
skill partway through a session, the agent follows the old steps, which may run scripts that
have changed or are gone.

**Why the stamp:** every skill command that changes anything starts with `prepare.py`, after the
sync that may install the change, so this catches any change to a skill, not just renamed
scripts. It adds a file read and a comparison, and no process. Typing a skill's command again
loads its new text and its new pre-approvals, with no need for a new session (tested); an agent
that invokes the skill again itself is asked first outside auto mode, so the skill asks the end
user instead.

**Why the other Markdown files:** an agent reads a skill's other Markdown files as steps too,
and may reuse that read for the rest of the session, as the handoff skill's update, audit, and
issue do with `update-issue.md`. A change there makes the session's steps out of date just
as a change to `SKILL.md` does, and the stamp check in `prepare.py` catches it even when an agent
starts its reads before the facts come back (0104's tests). A script or a settings file isn't
read as steps, so a change to one brings no `RELOAD`.

**Why the `s`:** on Windows, Codex's command rules don't match a command with an unquoted word
that starts with a digit, unless the word is a whole number, and about 10 stamps in 16 would
start with one ([0094: Pre-approved commands](0094-pre-approved-commands.md)). A letter first
keeps every stamp a plain word in every shell, so neither a command nor an agent has to quote it.

**Why one read, before setup writes anything:** with one read for the stamp and another for the
generated copy, a template saved in between puts the new text on disk with the old text's stamp,
which later brings a needless `RELOAD`. Reading all the text first also lets setup leave every
generated copy as it was when it can't read a file
([0118: Skill files setup can't read](0118-skill-files-setup-cant-read.md)), and would let it
check a whole skill before it changes the skill's copy, such as an end user's own skill once one
can opt in to being generated
([0110: Generating end users' skills](0110-generating-end-users-skills.md)). Files that aren't
text, such as images, don't count toward the stamp and can be large, so setup never holds more
than one of them at a time.

**Options set aside:**

- One read for the stamp and another for the generated copy, both from one list of the skill's
  files: a save in between still brings the needless `RELOAD`, and a text setup can't read can
  still leave the copy partly new.
- The stamp in single quotes: it works in every shell, but every command, and every agent that
  copies one, has to keep the quotes, and the tests' helpers split commands at spaces.
- `--stamp=<stamp>` as one word: a second spelling of the option
  ([0017: Command-line options](0017-command-line-options.md)).

**Look again if:** the agents reload a skill by themselves when its file changes.
