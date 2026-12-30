# dev-home: guidance for AI agents

This is my private repo for project handoffs and a general knowledge base, shared by my PCs
through GitHub. The tooling that works with it (the skills, the always-on operating rules,
setup.py, and sync.py) lives in my clone of dev-home-toolkit, at `{{TOOLKIT_DIR}}`.

## Privacy

- This repo is private. Treat my project repos as public.
- Never copy, quote, paraphrase, or mention anything from this repo in a project's files,
  commits, PRs, or issues. The only exceptions are an issue I approve word for word through the
  handoff skill's `issue` command, and text I approve word for word that the handoff skill moves
  into a project's own files, with the commits and pull request that add it; neither ever
  mentions this repo.
- No secrets, credentials, tenant or account IDs, or personal information about anyone other
  than me, anywhere here. Say where a secret is kept, never its value.

## What's here

- `handoffs/<service>/<project path>/HANDOFF.md`: one per project, filed by where it's hosted,
  such as `handoffs/github/you/tool/`. Projects on other servers go under
  `handoffs/other/<server>/<path>/`, and anything else, such as a folder outside git or a repo
  with no remote, under `handoffs/pcs/<pc>/`, used only on that PC and any that shares it. The
  handoff skill finds, reads, and updates them. Its scripts write each `project.json` there.
- `knowledge/`: my general knowledge base. `knowledge/README.md` is its index; the rules for
  files come with the knowledge skill.
- `rules/`: my rules, my own always-on preferences, which every session loads after the
  operating rules from dev-home-toolkit. `_all-agents/mine/` holds those for every agent on every
  PC, `<agent>/mine/` those for one agent (`claude-code`, `codex`), and
  `pcs/<pc>/_all-agents/mine/` and `pcs/<pc>/<agent>/mine/` the same for one PC alone, where
  `<pc>` is the PC's name in lowercase, with any character other than a letter or a digit as a
  hyphen. Add a rule to `my-rules.md` in the right folder, never to the rules file setup joins
  them into for each agent. Keep them short: every line costs tokens in every session.
- `skills/`: my personal skills, if any. Setup links them into Claude Code and Codex.
- `README.md`, `.gitignore`, and `.gitattributes`: dev-home-toolkit's own, which a sync puts back
  after an edit. An ignore pattern of mine goes in a `.gitignore` in a subfolder.
- `.drafts/`: git-ignored scratch space for text that leaves this repo, such as GitHub issue
  bodies. Nothing in it is ever committed.

## Personal skills (skills/)

- Frontmatter uses the standard fields, `name`, `description`, and `allowed-tools`, plus a field
  an agent documents for its own use where a skill needs it and no other agent reads that field
  differently. For a skill I only start myself, do as
  `{{TOOLKIT_DIR}}/templates/skills/think-it-through` does, for Claude Code and Codex. The name
  matches the folder name.
- After adding, renaming, or removing one, run
  `{{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py --quiet`.
- When renaming one, add its old name to `formerNames` in its `dev-home-skill.json` before
  committing, so my saved answers for it move too.

## Git

- Other sessions use this repo at the same time, so a file you didn't change may be someone's
  work in progress. Without my yes, never stage, commit, stash, reset, or
  discard it.
- Except for read-only commands, run git here only through
  `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py`. It syncs with GitHub; add `--message "<area>: <what>"`
  and the paths to commit exactly those paths first. Show its `PROBLEM` lines to me.
- Never delete a lock file such as `.git/index.lock`. If sync.py says git stayed busy, ask me.
- Commit messages read `<area>: <what>`, for example `handoff: you/tool` or
  `knowledge: powershell/pipeline-binding`. `sync.py` adds this PC's name at the end, in
  parentheses.
- Commit signing is turned off in this repo's own config on purpose. That is not bypassing
  signing; my project repos keep signing.
