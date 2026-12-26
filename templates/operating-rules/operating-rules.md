# Private repo: dev-home (rules loaded)

- `{{CONTENT_DIR}}` is my private repo, dev-home. It holds project handoffs and my general
  knowledge base. Change them only through their skills.
- Other sessions share dev-home. Except for read-only commands, run git there only through
  `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py`, and without my yes, never stage, commit, stash, or
  discard a file you didn't change.
- Never put project status or lasting decisions in auto memory. Lasting decisions go in the
  project's own files.
- Add personal skills to `{{CONTENT_DIR}}/skills/`, never to an agent's own skills folder, so every
  PC gets them. Each may be a copy of a skill kept elsewhere, such as in a project, a fork, or
  someone else's repository, so before changing one, ask me where to make the change, unless I've
  said where or the skill says. If a skill seems to be missing, run
  `{{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py --quiet`, then try again.
- Treat my project repos as public. In their files, commits, PRs, and issues, never quote
  dev-home, paraphrase its notes, or mention that it exists. The only exceptions are a skill's
  steps that have me approve the exact words first, and even those never name dev-home.
- Findings that only help work on one project's own code go where that project's AGENTS.md says
  research goes. Anything about a project that shouldn't be public stays out of its files.
- My rules are in `{{CONTENT_DIR}}/rules/`; `{{CONTENT_DIR}}/README.md` explains its folders.

<!-- skill: handoff -->

- A project's status, and anything about it that shouldn't be public, go in its handoff, through
  this skill.

<!-- skill: knowledge, preference: offerCandidates -->

- Knowledge candidate: only a general finding we checked this session (a test or the docs), or
  a pitfall agents keep hitting in my setup with a checked fix, worth its token cost. General:
  it would help any project using the same program, extension, library, or service, even one of
  mine, and names no tenant or private detail. Offer `Knowledge candidate: <folder/file>: <what>.
  Evidence: <what we ran or read>. Add it, commit, and push?` For a normal docs item of a project
  whose docs I can change, replace that last question with `It may belong in <project>'s docs
  instead. Docs, or add it to the knowledge base, commit, and push?` Most sessions have none;
  don't re-offer a no.

<!-- skill: pre-commit-change-check, preference: runBeforeCommit -->

- Run this skill before committing a project change, or asking me to. Neither is ready without
  its "Pre-commit change check" report.
