# 0099: Showing what changed in dev-home

**Built:** not yet.

**Decision:** `facts.py` gains two read-only outputs, run only when an agent asks for them, such as
when the end user asks what changed:

- for every file the sync lists as uncommitted, the lines that differ between the saved file and
  its last commit, cut at a fixed length per file, such as 200 lines
- the last 10 commits to this project's handoff, and the last 10 to `knowledge/`, each with its
  date, hash, and message

They never take a lock (`--no-optional-locks`), and the tests check that they only read. Agents
still run git in dev-home only through `sync.py`. Decided by the developer on 2026-10-12.

**Why:** agents may run git in dev-home only through `sync.py`, which can't show what changed, so
an agent asking "Commit and push it?" can't show what it would commit. The rule stays.

**Costs:** they show only those two things: not an old commit's lines, one note's commits, or a
search of old commits.

**Options set aside:**

- Allowing read-only git in dev-home: agents can misjudge what only reads, especially in Codex; a
  broad command pulls every project's notes into the session; and the rule is in the operating
  rules and in each skill that writes to dev-home, plus each dev-home's `AGENTS.md`.
- Changing nothing.

**Look again if:** a session needs one of those. Since `7491b1e`, each skill pre-approves its
scripts with any arguments, so an output that takes a name or a phrase would run without asking
too.
