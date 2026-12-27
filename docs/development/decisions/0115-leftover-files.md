# 0115: Leftover files

**Built:** yes.

**Decision:** the files that sessions leave on a PC where git ignores them, such as test scripts,
builds, recordings, and backups, are never listed in a handoff. They go in one folder, such as the
project's `temp/`, whose own `README.md` lists what's kept there and why. The handoff has one
bullet for it, in that PC's part of Environments: `Leftover files:` and the folder.

- **What isn't on the list is unsorted,** however old it is and whichever session left it. The
  `local-work` topic of `facts.py`, which only an update and an audit ask for
  ([0103](0103-what-a-new-session-wont-have.md)), names up to ten such files and folders, and any
  on the list that are gone.
- **Each update asks about them, as one question,** with what its own session left and any older
  leftover script it ran. It shows a numbered plan: add to the project, keep, or delete
  ([0114](0114-whose-idea-an-item-is.md) says why it isn't lettered). It looks for code first, and
  says which code a deletion would take along. Nothing changes without a yes.
- **What's kept goes on the list,** so no update asks about it again.
- A file that another session may still be using is left out, and comes up again at the next update.

Decided by the developer on 2026-12-25.

**Why:**

- Handoffs filled up with lists of these folders. In one dev-home on 2026-12-25, one PC's notes for
  one project held 10,364 words, 61% of them about leftover folders, script by script. Rule 2
  ([0096](0096-what-a-handoff-keeps.md)) kept where a backup is, and what still needs doing, so 23
  saves of those notes since it was built had left most of them.
- Little of it was used again. Of the 117 scripts those notes named, sessions ran 17 a week or more
  later, 5 of which the notes didn't name.
- The session that made a file knows what it's for. Of 51 sessions that made something in such a
  folder, 49 saved the handoff at least once, and 109 of the 110 scripts agents wrote there came
  before that session's last save. So an update is nearly always in time, with a few files to judge:
  a session that left scripts left 3, at the median.
- A list, not a date, says what's been sorted. Another session often saves within a day of a folder
  being made, so a check for what's new since the last update, leaving out recent ones, would pass
  many over for good: 50 of 52 unnamed folders in one project, 21 of 21 in another, and 4 of 20 in
  a third.
- The list sits with the files, since only that PC has them. A session reads it when it needs a
  script, not on every read of that PC's notes.

**Tests:** on 2026-12-25, two fresh agents on Opus 5.6 worked in a made-up project with nine
leftover folders, using the real check. The first ran an update. In one plan, it suggested adding
three scripts to the project, one of them buried in an old copy of the project; keeping a backup the
end user had asked to keep, and a file nobody could explain; and deleting the rest. It left out a
folder that another session was using, and changed nothing before the yes. Before deleting, it
looked again, and kept a folder that had changed since. It deleted the leftover copies of two
scripts before the project had them committed, so the steps now say to wait for that. The second, a
new session asked for a script that was already on the list, found it there and used it. Untested:
Codex, a first update that has to make the list, an audit, and that last step's wording.

**Costs:** reading the folder and its list took 1 to 4 ms on a fast PC, for the three largest such
folders there, on each update and audit in a project whose handoff names one. The question adds an
answer to an update when files were left. Another PC can't see the list. In a cloud session that
ends without an update, the files are gone.

**Options set aside:**

- Naming in the handoff only the scripts and backups that will be used again: a line for each,
  read every time, and nothing to tell a sorted folder from one nobody has looked at.
- A `README.md` in each leftover folder: 13 of the 29 found in one project were copies of the
  project's own, so an unsorted folder would look sorted, and finding a script means searching them
  all.
- The audit going through the folders: an agent that didn't write the files would judge hundreds of
  them weeks later, and only about one in five updates and audits is an audit.
- A skill for cleaning up: the folders fill again until someone runs it, and its description loads
  in every session.
- Deleting without asking what a session made itself: an update is a command to change the handoff,
  not to delete files.

**Look again if:** agents skip the list or write scripts it already names, the lists themselves grow
long, or folders pile up from sessions that never ran an update.
