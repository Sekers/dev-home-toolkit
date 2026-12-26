# 0011: Folders for shared skill files

**Built:** yes, except: `templates/skills/_shared/text/`, which comes with
[0012: Shared skill text](0012-shared-skill-text.md).

**Decision:** one skill's files live in its own folder under `templates/skills/`, and what
several skills share lives beside those folders, in `templates/skills/_shared/`, in a folder for
its kind: `scripts/` for scripts, which setup fills in and installs, and `text/` for the text that
a development task fills into each skill
([0012: Shared skill text](0012-shared-skill-text.md)). Changed by the developer on 2026-12-01 and
2026-12-02.

**Why:**

- Everything about the skills sits under `templates/skills/`, kind first
  ([0100: Kind first](0100-kind-first.md)).
- The underscore marks `_shared` as not a skill, as dev-home's `rules/_all-agents/` does, and a
  skill's name can't contain one, so the two can't clash.
- `scripts/` and `text/` stay apart because setup installs the scripts and never reads the text.
- The scripts and the tests take a folder there for a skill only when it holds a `SKILL.md`, so
  `_shared` needs one exception: setup's step that removes a generated folder whose skill is gone
  keeps it.

**Options set aside:**

- A folder for each kind beside `templates/skills/`, `templates/shared-skill-scripts/` and
  `templates/shared-skill-text/`, as this decision first set: no extra layer and shorter command
  paths, but three skill folders at the top of `templates/`, and more as skills come.
