# What setup changes on your PC

Setup doesn't copy the skills into Claude Code's and Codex's folders. It adds links there
instead: a link is a folder entry that points to a folder somewhere else, and the agents read
through it as if the files were right there. So when a sync or an update changes a skill, the
agents see the change at once, with nothing to copy. On Windows, setup makes each folder link as
a directory junction, which needs no admin rights and no Developer Mode. Your always-on rules are
the exception: each agent gets them as one file setup writes in its folder, the operating rules
and your rules joined, which setup writes again at each sync.

- **In your dev-home-toolkit folder,** three things that belong to this PC only. Git ignores them,
  so they never go to GitHub, and an update never overwrites them.
  - `internal\.generated\`: this PC's copy of the skills and the scripts they share, at the same
    paths they have under `templates/`. In this repo, they hold a placeholder wherever a folder
    path goes, because everyone keeps their folders in different places. Setup writes a copy with
    this PC's real paths filled in, and that copy is what the agents use. The paths have to be
    written out in full, because the commands a skill may run without asking you are matched by
    their text, paths included. When Codex is set up on this PC, the copy also says how to type a
    skill's commands there, such as `$handoff next`. Setup rewrites this folder whenever it runs,
    so don't edit it; put skills of your own in your dev-home. When setup can't read one of these
    files or the file it's made from, such as one another program has locked, it leaves all of
    these skills and scripts as they were, says so, and tries again on its next run. Python adds
    `__pycache__` folders beside the scripts when they run, so they start faster next time; setup
    leaves those alone. Setup also writes
    `skill-states.json` there: whether it added each skill to your agents on this PC, and if not,
    why, with each skill's summary, which `/dev-home skills` shows. In `last-written\`, it keeps a
    copy of the rules file it last wrote in each agent's folder, of `dev-home-toolkit.rules` in
    each Codex home, and of your dev-home's `AGENTS.md` and `CLAUDE.md`, by which it knows each
    file is still its own. And when a Python doesn't run as setup checks it, setup notes it in
    `failed-pythons.json` there, so syncs don't wait for it again until that Python changes.
    `new-dev-home.lock` there is the file setup locks while it clones or creates your dev-home, so
    two runs of setup can't do either at once; the lock goes when the run ends, and the empty file
    stays. `README.txt` there says what's in the folder.
  - `internal\.python\`: a directory junction to the folder of the Python the skills' scripts
    run with, so every skill command can name `internal\.python\python.exe` here: a short path,
    the same on every PC, with no spaces to quote. Setup only uses a Python you've installed,
    and never installs one. It picks the first of these that runs:
    1. The Python install manager's commands, in `%LocalAppData%\Python\bin`, whose
       `python.exe` runs the install manager's default Python, and moves on to newer ones as
       you install them.
    2. The newest Python 3.12 or later in the registry, which is where the traditional installer
       records one, leaving out test releases such as 3.16.0a1.

    Every run checks that the junction still leads to the first of those, which starts no
    program. When another comes first, such as a newer Python you installed with the
    traditional installer, setup starts it once to check that it runs, then points the junction
    at it and says so in a `LINKED` line.
  - `local-settings.json`: this PC's answers to setup's questions: where your dev-home is,
    whether to install updates automatically, which Claude Code folders to set up, and which not
    to, whether to set up Codex, the date to ask again about a folder you're to be reminded of,
    your answers to the settings dev-home-toolkit recommends for each Claude Code folder, which
    skills to add to your agents, and the skills' preferences. It also holds the settings you
    change in the settings menu or with `/dev-home configure`: how often syncs check GitHub for
    updates and for dev-home's changes, the size of your rules past which a sync warns, and how
    much of `AGENTS.md` Codex reads. The scripts read it to find your dev-home. Its dated backups,
    such as `local-settings.json.bak-YYYYMMDD-HHMMSS`, go beside it.
    Setup removes a setting nothing declares any more, such as one misspelled in a hand edit,
    and says so, after a backup of the file. A folder listed twice, such as by `~` and in full,
    it merges into one entry the same way, keeping a yes over a no, and either over a reminder.
    It never overwrites a file it can't read as JSON,
    or one with a `schemaVersion` it doesn't know. One in an older layout, from before its
    settings were grouped, it offers to set aside, as a dated backup beside it, and then asks its
    questions again.
- **In each Claude Code folder you said yes to** (`~\.claude`, and any extra ones):
  - Links in `skills\` to each skill added to your agents on this PC (this repo's, and your own
    from dev-home; see [A skill's dev-home-skill.json](dev-home-skill-json.md)).
  - `rules\dev-home-rules.md`: the operating rules and your rules joined, which Claude Code loads
    with every other `.md` file in `rules\` (see [Rule files](rule-files.md)). Setup rewrites it
    whenever it runs. Lines it didn't write there, such as one added by hand, it first moves into
    your dev-home, and commits and pushes them, so it never replaces them unsaved.
  - `settings.json` gets your dev-home and dev-home-toolkit folders in
    `permissions.additionalDirectories`, so Claude Code can use them from any project. Your yes to
    the folder approves this, and every sync puts it back if it goes missing, with a backup.
  - In each folder other than `~\.claude`, `settings.json` also gets two patterns in
    `claudeMdExcludes`. Claude Code loads the `CLAUDE.md` and `rules\` it finds in every folder
    above where a session starts. So a session of another account, started anywhere under your
    user folder, loads `~\.claude`'s as if they were the project's own instructions, until Claude
    Code fixes it ([anthropics/claude-code#79233](https://github.com/anthropics/claude-code/issues/79233)).
    The patterns keep them out of that folder's sessions. Your yes to the folder approves them
    too, and every sync puts them back if they go missing.
  - Each setting dev-home-toolkit recommends that you say yes to for that folder, such as
    `"attribution": {"commit": "", "pr": "", "sessionUrl": false}`, which leaves Claude Code's
    name out of your commits and pull requests. Setup asks about each one once per folder, in a
    terminal or through `/dev-home configure`, showing its value now and what that means, and
    writes your yes in `settings.json`, with a backup, in the same write as the lines above. Once
    you've answered, it never changes the setting back or asks again, even after you change it in
    Claude Code's `/config`; `/dev-home configure` shows the value and sets it again on a yes. It
    doesn't offer them where it won't rewrite `settings.json`, such as one with comments.
  - If `settings.json` has a setting dev-home-toolkit recommends written more than once, such as
    `attribution`, every sync takes out the earlier copies, with a backup. Claude Code uses only
    the last copy, so nothing it does changes. Whenever setup changes the file, any other key
    written more than once keeps only its last copy too, and setup says so.
  - Your own `CLAUDE.md` there is never touched.
- **For Codex,** once you've said yes to it, in every Codex home (`~\.codex`, and any extra
  ones). Every home reads the same skills, so it's all of them or none:
  - Links in `~\.agents\skills\`, which every Codex home reads, to each skill added to your
    agents on this PC.
  - `AGENTS.md` in each home, such as `~\.codex\AGENTS.md`: the operating rules and your rules
    joined, as for Claude Code, since Codex reads one always-on file there. Setup rewrites it
    whenever it runs, first moving into your dev-home any lines it didn't write there, or an
    `AGENTS.md` that was there before setup, as for Claude Code. It never changes an
    `AGENTS.override.md`, and says so on every sync while one has text, since Codex then reads it
    in place of `AGENTS.md`.
  - `config.toml` gets dev-home in `[sandbox_workspace_write]` `writable_roots`, so Codex can
    edit handoffs and knowledge from any project. Your yes to Codex approves this, and every sync
    puts it back if it goes missing, with a backup. Its `project_doc_max_bytes` is raised to at
    least `codex.instructionsMaxKiB`, 128 KiB unless set, and never lowered. Codex joins its
    global `AGENTS.md` with a project's own `AGENTS.md` files and stops reading at 32 KiB by
    default. The global file comes first, so the cut would fall on the project's own
    instructions, without a warning.
  - `rules\dev-home-toolkit.rules` in each home: Codex's command rules for dev-home-toolkit's
    own commands, such as its syncs, so Codex runs them outside its sandbox, where your GitHub
    sign-in works, without asking. Codex's sandbox on Windows runs commands as a separate
    account, which can't use your sign-in, so without these rules Codex couldn't sync, commit, or
    push. Your yes to Codex approves this file. Setup rewrites it whenever it runs, so put rules
    of your own in another file in that folder: a hand edit goes to the Recycle Bin, and setup
    writes its own again. Codex reads its rules only when it starts, so when setup writes or
    changes the file, it says to restart Codex. Which commands the rules cover, and how they
    differ from Claude Code's approvals, is in
    [Commands that run without asking](approvals.md).
- **If you say no later,** to a Claude Code folder or to Codex, setup removes what it set up
  there, naming each as it goes:
  - In a Claude Code folder: its links in `skills\`, its `rules\dev-home-rules.md`, your
    dev-home and dev-home-toolkit folders in `settings.json`'s
    `permissions.additionalDirectories`, and its two patterns in `claudeMdExcludes`, with a
    backup. Recommended settings you said yes to stay, since they're yours.
  - For Codex: the `AGENTS.md` and `rules\dev-home-toolkit.rules` it wrote in each home, the
    rules file once the Recycle Bin has any hand edit to it, its links in `~\.agents\skills\`, and
    your dev-home in each `config.toml`'s `writable_roots`, with a backup.
    `project_doc_max_bytes` stays, since it gives Codex no access.

  Lines setup didn't write in a rules file it removes go into your dev-home first, as on any run
  (see [Rule files](rule-files.md#where-they-go)). Your own files, links, and settings there
  stay, though an entry you added yourself for the same folder, or the same pattern, goes too;
  the backup keeps it. Other agents that read those
  skills folders lose dev-home's skills too: GitHub Copilot, Gemini CLI, and Cursor read
  `~\.agents\skills\`, and Cursor also reads `~\.claude\skills\`.
- **If a skill isn't added to your agents on this PC,** because you said no to it, it's marked as
  not recommended and you haven't said yes, it works only on another operating system or in
  another agent, or it's one of yours named `synced`, a name Claude Code keeps for the skills it
  downloads from claude.ai, setup removes its links from those skills folders, naming each as it
  goes, and puts them back once that changes. A program or a Python version the skill needs
  never takes its links out. The skill's copy in `internal\.generated\` stays where it is.
- **Beside your dev-home's folder, while setup clones it:** a folder named for it with `.cloning`
  added, such as `C:\Programming\dev-home.cloning`. Setup clones into it, and moves it into place
  only once the clone is complete, so a clone that stops partway, even when you close its window,
  never leaves a half-made dev-home that setup would take for yours. Setup deletes what such a
  clone left there right after a clone fails, and before it clones again. Anything else in that
  folder's place, it leaves alone and reports.
- **In your dev-home's own git config:** commit signing off, pulls that merge rather than rebase,
  and `core.longpaths` on, since `rules\` can need paths longer than Windows' default limit. With
  signing off, a commit never stops in the middle of a sync to ask for your signing passphrase.
  Your project repos keep signing as usual. Setup does this only in a folder that is a dev-home,
  with `dev-home.json`. The one exception is `core.longpaths` in a repo setup clones as your
  dev-home: git turns it on as the clone starts, so a long path can't stop the clone partway.
- **In your dev-home itself:** an empty `my-rules.md` wherever one is missing in `rules\`, for
  every agent and for each agent set up on this PC (see [Your rules](../guide/your-rules.md)),
  committed and pushed. When `knowledge\README.md`, the knowledge base's index, is missing, setup
  puts it back as your last commit has it, or, when that commit has none, creates it with only its
  title, committed and pushed too. And after your yes, `dev-home.json`, which says whether dev-home
  is in active use on one PC or on several, so each sync knows how often to check GitHub. Every
  copy shares it, so setup commits and pushes the change; git's history is its backup.
- **`README.md`, `.gitignore`, and `.gitattributes` in your dev-home:** dev-home-toolkit's own
  files, the same on every PC. When an update changes them, the next sync brings them up to date,
  and commits and pushes them. An edit you commit to one is replaced at the next sync, which says
  so; dev-home's git history keeps your version. So your own ignore patterns go in a `.gitignore` in
  a subfolder, such as `skills\.gitignore`, and your own attributes in a `.gitattributes` there.
  `dev-home.json` says which version of the files your dev-home has. A PC with an older
  dev-home-toolkit leaves them alone, and so does one whose dev-home-toolkit comes from a different
  source, which asks (see [Where updates come from](scripts.md#where-updates-come-from)).
- **`AGENTS.md` and `CLAUDE.md` in your dev-home:** what an agent working in dev-home needs to
  know, with this PC's commands, so they differ from PC to PC, and dev-home's `.gitignore`
  keeps them out of git. Setup rewrites both whenever it runs. An edit you make to either goes
  to the Recycle Bin first, as a file named such as `AGENTS from dev-home, as edited.md`, and
  setup puts the file back and says so. Your own guidance for agents goes in your rules. If the
  Recycle Bin can't take the edit, setup leaves the file as you edited it and says so on every
  sync, until the bin takes it. Running setup in a terminal tries the bin again, and if it still
  can't take the edit, shows it to you and asks whether to delete it for good instead.
  `/dev-home configure` shows you the edit too, and deletes it for good if you say so.

**To remove it all:**

1. In a terminal, run `py C:\Programming\dev-home-toolkit\setup.py`, and in the settings menu,
   answer no for each Claude Code folder and for Codex. When you leave the menu, setup removes
   what it set up there, as "If you say no later" says above.
2. Check that the run ended with no `PROBLEM` line about something setup couldn't remove. If you
   like, also take out what a no leaves: `project_doc_max_bytes` in each Codex home's
   `config.toml`, any recommended settings in each Claude Code folder's `settings.json`, and
   setup's dated backups of both files.
3. Delete the link to Python with `cmd /c rmdir <link>`, where `<link>` is the full path of
   `internal\.python`, so that deleting the folder it's in can't delete your Python's files.
4. Delete your dev-home-toolkit folder.

Your dev-home stays as it is, but its `AGENTS.md` and `CLAUDE.md` name commands in the folder you
deleted, so delete them too.
