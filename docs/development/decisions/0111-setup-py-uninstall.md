# 0111: setup.py --uninstall

**Built:** not yet.

**Decision:** `setup.py --uninstall` removes dev-home-toolkit from the PC, and asks before
deleting this PC's copy of dev-home. It never deletes anything in dev-home on GitHub.

- Always removed: the links setup made in each Claude Code folder's `skills\` and in
  `~\.agents\skills\`; the rules file setup wrote for each agent, `rules\dev-home-rules.md` in each
  Claude Code folder and `AGENTS.md` in each Codex home, only once the lines setup didn't write in
  it are saved in dev-home, as a no to a folder does
  ([0064: Each agent's rules file](0064-each-agents-rules-file.md)); Codex's command rules,
  `rules\dev-home-toolkit.rules` in each Codex home, once the Recycle Bin has any hand edit to them
  ([0094: Pre-approved commands](0094-pre-approved-commands.md)); and the dev-home lines setup added
  to `settings.json` and `config.toml`, with the `claudeMdExcludes` patterns, shown as a diff, after
  a yes. Then the dev-home-toolkit folder itself, which holds the generated files, the Python
  link, and `local-settings.json` with its backups. Each link is removed by itself first,
  `internal\.python` included, never with a recursive delete ([scripts.md](../scripts.md)).
- Asked: "Also delete this PC's copy of dev-home? It stays on GitHub. [y/N]". Keeping it is the
  default, since it's the end user's own data. It's kept anyway, with the reason, while it has
  uncommitted changes or commits GitHub doesn't have.
- It shows a warning in red text first. After the yes, and before it removes any link, setting,
  or folder, it checks, with one local git call, whether this PC's dev-home has commits GitHub
  doesn't have, as far as this copy last saw. Only then does it ask whether to sync dev-home with
  GitHub, saying how many, since nothing syncs dev-home after an uninstall; with none, it neither
  asks nor syncs.
- A failed check or sync never stops the toolkit's removal: when the check fails, such as when
  dev-home has no upstream branch, setup keeps dev-home's copy, says why, and goes on; after a
  failed sync, only cancel, the end user's own answer, stops it. A yes runs only the sync's git
  part, as `commit_for_setup` does (`then=False`: no update check, and no setup, which would
  re-create the links), fetching every time. If the sync fails, setup shows its lines, with the
  reason git gave, then asks: try again, continue without syncing, or cancel. Try again runs it
  again, and asks again if it fails. Continue without syncing goes on as a no does. Cancel stops
  with nothing removed. A retry fixes a lost connection, a rejected push, or a busy git; a merge
  conflict, or uncommitted files that block the merge, needs fixing first.
- Both questions are yes or no: [0040: Answers to offers](0040-answers-to-offers.md) lists only
  the answers that do something different, and an uninstall never comes back.
- Its removal code is the code a no to a folder or a skill uses
  ([0054: Removing what setup set up](0054-removing-what-setup-set-up.md)).

Decided by the developer on 2026-10-12, changed on 2026-10-22.

**Why:**

- The question, with keeping as its default (recommended, and confirmed by the developer):
  dev-home holds the end user's own handoffs, knowledge, and rules, so deleting it is their
  choice; and the rules setup took over from a Codex home live only in dev-home. chezmoi's
  `purge` deletes its local clone, asking first unless it's given `--force` (its reference page,
  read 2026-12-23); the separate question and its default are dev-home-toolkit's own design.
- The sync question only when commits are unpushed (the developer's choice, 2026-10-12): where
  nothing is unpushed, a yes could only pull other PCs' commits into a copy being removed or left
  idle. A no while commits are unpushed loses nothing, since the copy is then kept.
- A failed check or sync never stops the removal (the developer, 2026-10-22).

**Options set aside:**

- For what it removes (2026-10-12, confirmed 2026-10-22):
  - Keeping dev-home's copy without asking, as the docs' steps for removing it by hand do:
    removing it all after a trial leaves a folder to delete by hand.
  - Deleting both folders always, as first planned: the warning's yes alone deletes the end
    user's data, and the copy is kept anyway while it has unpushed work.
  - Links and settings only: both folders are left to delete by hand.
- For the sync (2026-10-22):
  - Always syncing, with no question: about a second of network for nothing in the usual case,
    and it pushes a commit made by mistake without asking.
  - No sync, only the check: unpushed commits mean syncing by hand, then running the uninstall
    again.
  - Always asking: where nothing is unpushed, a yes could only pull other PCs' commits into a copy
    being removed or left idle.
  - Contacting GitHub before the count: it would only catch commits GitHub lost after this PC
    pushed them, through a force push or a deleted repo that nothing in dev-home-toolkit does, at
    the cost of a network call and another way to fail.
