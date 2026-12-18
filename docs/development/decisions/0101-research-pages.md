# 0101: Research pages

**Built:** yes.

**Decision:** `docs/development/research/` holds two kinds of page, in one flat folder, listed
apart in its README:

- a subject page for how an outside program, such as Claude Code, Codex, git, or Windows, treats
  dev-home-toolkit, kept current: each finding carries its date, the versions, and an evidence
  label as the knowledge skill's `filing-rules.md` defines them, and where behavior differs by
  version, both stay
- an investigation page for a test of dev-home-toolkit's own designs, saying what was tested,
  how, when, the results, the limits, and when to redo it

[Writing the docs](../writing-docs.md) holds the rule, and AGENTS.md points to it. Decided by the
developer on 2026-12-18.

**Why:**

- How Claude Code and Codex treat dev-home-toolkit changes with their releases. On investigation
  pages alone, those facts scatter across pages by when they were checked, each true as of then,
  so a reader has to work out which is current, and each goes stale where it sits. A subject page
  is one current place per subject.
- Each agent added later ([0073: Agents added later](0073-agents-added-later.md)) brings facts of
  this kind, such as which folders it reads, how a skill is run by name, its permission modes,
  and its subagents. It adds a section to each subject page, rather than a page per check.
- A test of dev-home-toolkit's own design, such as a fresh-agent test or a timing, keeps its
  full method and results on an investigation page.
- Subject notes for outside programs, with labeled evidence, are an established practice, and
  the labels are ones this repo already defines.

**Costs:**

- A writer picks the kind: how an outside program behaves goes on a subject page, and a test of
  this repo's own design on an investigation page.
- A subject page changes under the decisions that cite it. Its dated entries soften that, and so
  does a decision that carries its key evidence with dates, as
  [0094: Pre-approved commands](0094-pre-approved-commands.md) does.

**Options set aside:**

- One page per investigation, the rule `bd0cb15` set to give research with no decision yet a home
  outside the decisions; nothing records pages per subject being weighed then. Facts about each
  program scatter by date and go stale where they sit, more so with each agent added.
- Investigation pages only, with the research README grouped by subject: easier to find, but the
  facts still sit on several pages, each as of when it was written.
- Subject pages only: a test of this repo's own skill text isn't a subject.
- Subfolders by kind: they'd move the existing pages and break the decisions' links to them, for
  a dozen pages that one list handles.
- Decisions and research in `docs/decisions/` and `docs/research/`, beside `docs/development/`:
  `docs/` also holds end users' pages, kept ready to publish
  ([0098: A website for the docs](0098-a-website-for-the-docs.md)), so pages for developers stay
  apart.

**Look again if:** subject pages go unmaintained, so their dates fall behind, or the folder grows
enough that subfolders are worth the broken links.
