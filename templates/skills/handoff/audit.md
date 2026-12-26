# Audit

The steps for `/handoff audit`, read as step 3 of "Changing the handoff" in
`{{SKILL_DIR}}/SKILL.md` says. "Update", "Asking the questions waiting", "Ending an update", and
"Further files" are in `{{SKILL_DIR}}/update-issue.md`, and the other sections this file names are
in that `SKILL.md`.

## Audit

`/handoff audit` first brings the handoff up to date, then has a second agent, with no context
from this session, read it as a new session would, and report what a new session couldn't act
on. This session then fixes what it can. It follows "Changing the handoff", with Read steps 1
and 2 run once, and these steps for the edit:

1. Anything after `audit` must be a model or an effort level your agent product accepts, in
   either order, such as `/handoff audit sonnet xhigh`. If anything else follows, treat it as a
   question: answer it, and ask before starting an audit.
2. Do a full update, as in "Update", and commit it, holding back its "Ready for a new session" line
   and its ideas, which step 7 gives, and its questions, such as the exact text of an item to move
   into the project's own files, and their changes. Once step 4 has started the second agent, ask
   those questions as "Asking the questions waiting" says, adding that the audit may bring more,
   and commit each answer's change; in Codex, whose chat waits, step 7 asks them.
3. Tell the user, word for word: "I'm having a fresh agent read the handoff the way a new session
   would, and list anything that's out of date, contradictory, missing a next step, or no longer
   needed. This can
   take several minutes and cost more than most commands, more for a long handoff." Then add, in
   Claude Code, "You can keep working while it runs."; in Codex, "This chat waits until it's
   done." When the command named a model or effort, put it after "a fresh agent", such as "a
   fresh agent, on Sonnet at xhigh effort,".
4. Start the second agent (a subagent) fresh, without this conversation: in Claude Code, a
   general-purpose agent, never a fork. Start it in the background where your agent product
   allows it.
   - Neither named: name neither, so it runs on the session's model and effort.
   - A model named: that model, at the named effort, or at xhigh when none was named. Without an
     effort, the agent product would run another model at that model's own saved or default
     level, which can be as low as medium.
   - Only an effort named: that effort, and no model.

   First run `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py --skill handoff --stamp
   {{SKILL_STAMP}} items` in the project. It only reads, and prints one line for each item in Work
   in progress, To do, Bugs, and Waiting on others: its section, line, and number of words, who it
   says it's from, the days since it last changed, and its first words. Then give the agent this
   task, with the handoff's full path and the project's folder filled in, and those lines at the
   end:

   > You're a new session with no memory of earlier work, about to pick up a project from its
   > handoff. Change no file, and run nothing that writes; reading files and read-only git
   > commands are fine. The handoff is `<handoff>`, and the project is in `<folder>`. Start with
   > the project's AGENTS.md, or its README if it has none, for where it keeps its decisions and
   > rules. Go through every section of the handoff, and every file beside it that a `details`
   > link names, and report each item that a new session, on another PC or in another agent,
   > couldn't act on without asking the user something already answered:
   >
   > - out of date: the project's files, or a later item or decision, have overtaken it
   > - contradicting another item, its own `details` file, or the project's files
   > - a summary that leaves out a rule its `details` file says always to follow
   > - pointing to an item, section, or file that doesn't exist, or by a name that doesn't match
   > - unfinished work without what's done, what's next, or the files and branches involved
   > - a decision, built or not, whose reasons and options set aside are in neither the project's
   >   files nor the handoff
   >
   > For each, give the item's line in the handoff and quote its first few words, say what's
   > wrong, and give the evidence: a file and line, or a commit. Then list the text that rule 2
   > of "Rules for every handoff", or the paragraph that ends "Sections", in
   > `{{SKILL_DIR}}/SKILL.md` keeps out of a handoff (read only those, and Check results, To do,
   > Private notes, and Environments in "Sections", there), and any Check results bullet that holds
   > no kind, one line per item: its file, line range, first few words, and which kind of record or other
   > text it holds, the longest first, leaving out what you're unsure of. Then say which items you'd
   > clean up, judging each by the project as it is now, never by its age alone:
   >
   > - finished, with the evidence
   > - combine: items about the same thing, or of the same kind, that would lose nothing as one
   > - belongs elsewhere: about another project, how the user likes to work, or one PC; say where
   > - drop: nothing would be lost without it; say why
   >
   > Leave out an item from `(the user)` or `(agent, agreed)`, unless it's finished or you'd combine
   > it. Give each item's line, and say what it is and why in words that someone who hasn't read the
   > handoff can follow. If they don't all
   > fit, name the files and sections you didn't cover. Report only real problems, and say
   > "none" for a part of the report with none. Keep the report under 1,500 words.
5. When it reports, read only the parts of the handoff its findings point to: each item it
   quotes, and both items of a contradiction. Read each at the line the finding gives, and when
   its first words aren't there, search for them, since another session may have moved it. This
   takes the place of step 3 of "Changing the handoff": an edit that replaces only the text it
   targets keeps whatever another session changed elsewhere. Check each finding against those
   parts and the project's files as they are now, and drop any finding you can't confirm, or
   whose text has changed since.
6. Fix each finding that the handoff or the project's files settle, such as a pointer by the wrong
   name, or an item that a later decision has overtaken, and remove text that rule 2 or the end of
   "Sections" keeps out, from every item, as "Update" says for what you remove, keep, and offer to
   move into the project. When two items contradict each other and a recorded decision settles
   which is right, follow the later decision, and say so. A finding about Next up is upkeep or a
   suggestion, as "Update" says. Never reword text the end of "Sections" keeps word for word,
   which removing part of it does: when a finding touches it, ask instead. A fix in the project's
   own files is shown as exact text first, as in "Update". Of the cleanup, do only what's
   clear-cut without asking: remove what's finished, on evidence you checked; merge two items that
   say the same thing; and move each item the list shows past 100 words, as "Further files" says.
7. Commit as in "Changing the handoff". Then report, starting with the "Ready for a new session"
   line, as in "Update": tell the user each change and why, in one line each, but removals in one
   line per file or section. When nothing is wrong, say so, and commit nothing.
   Then ask, as "Asking the questions waiting" says: first each held question with no answer yet,
   asking again one you asked while the second agent ran, then each thing only the user can
   answer, such as a missing reason, then the cleanup below. Make each answer's change and commit it
   as in "Changing the handoff". Finish as "Ending an update" says.

### Cleanup questions

Check each item the second agent would drop, combine, or move, and ask about those you agree with:

- Put at most ten that need the same answer in a group. Each group is one question. Number its items
  from 1, and say what each is and why, in plain words rather than the handoff's own.
- End with `Drop these <n>, commit, and push? You can also say which to keep.`, or the same for
  combining, or for moving, saying where each goes. For the user's own rules, show the exact text.
- An item made by combining others keeps all their details, in a file of its own when it's long.
  It's from `(the user)` when any of them was, or else `(agent, agreed)`. Fix any item that refers
  to one of them by name.
- Save each answer before the next question. Mark what the user keeps `(agent, agreed)`, or `(the
  user)` when they say it's theirs, so that no later audit asks about it again.
- When they say to stop, or to go on later, save the questions left in one Work in progress item,
  naming each item they cover by its opening words, so that a later session can ask them. Say how
  many are left.
- When they want one back, such as "bring back 3", restore it from dev-home's git history, marked
  the same way.
