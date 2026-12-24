# 0110: Generating end users' skills

**Built:** not yet.

**Decision:** setup generates an end user's own skill, as it does dev-home-toolkit's skills, only
when the skill opts in, through a flag in its `dev-home-skill.json`. Every other skill is linked
as written, and a skill made elsewhere is never asked to follow a format of dev-home-toolkit's. A
generated skill can use a small public set of placeholders, such as `{{PYTHON}}`,
`{{SKILL_DIR}}`, and `{{CONTENT_DIR}}`; those that name dev-home-toolkit's internals stay private,
since public names freeze at 1.0.0. Decided by the developer on 2026-10-17.

**Why:**

- A skill that isn't generated can't use placeholders, so an end user's own skill can't name
  dev-home-toolkit's Python or a path that's right on every PC: its paths and Python break across
  PCs and operating systems. Generated, it gets `{{PYTHON}}`, and pre-approved commands that work
  on every PC.
- Opting in, not by default: skills made elsewhere are never asked to follow a format of
  dev-home-toolkit's, and an explicit flag can't be tripped by accident.
- A `python` requirement only means something for a skill that runs dev-home-toolkit's Python, so
  with the opt-in it gets a reliable meaning for end users' skills too
  ([0062: Keeping a skill off](0062-keeping-a-skill-off.md)).
- To be built after the product's rename and the glossary
  ([0063: The product's name](0063-the-products-name.md),
  [0075: Glossary](0075-glossary.md)), which are done, since its flag and placeholders become
  public names that freeze at 1.0.0.

**Costs:** an opted-in skill's edits take effect at the next setup run. Its path changes once,
when it opts in, and Codex records a turned-off skill by its path. An older dev-home-toolkit that
doesn't know the flag links the skill with its placeholders unfilled, and reports the flag as a
field it doesn't know.

**Options set aside:**

- Generating only dev-home-toolkit's skills, as today (recommended at first): end users' own
  skills would stay without placeholders, so their paths and Python break across PCs and
  operating systems.
- Generating every skill: an edit would take effect only at the next setup run, and a copied
  skill with `{{...}}` text, such as a template, needs care.
- Generating any skill that uses a placeholder: implicit, so a typo or a copied template can trip
  it, and a skill's path changes the first time it uses one.
- No new format, with the always-on rules naming dev-home-toolkit's Python in words for a skill
  to use: a line in every session, and no pre-approved commands.
