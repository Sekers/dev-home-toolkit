"""The agents setup sets up, one entry each in AGENTS: how each names its folders, where they are,
and how setup saves the answers about them. Each agent's own code is in a module beside this file,
such as codex.py (decision 0100, "Kind first").

settings.py loads this file, so this file loads no agent's module: those load settings.py."""

from dataclasses import dataclass

# Where each agent's folders are in local-settings.json (see FOLDER_SETTINGS in settings.py).
CLAUDE_FOLDERS = "claudeCode.folders"
CODEX_HOMES = "codex.homes"


@dataclass(frozen=True)
class Agent:
    """An agent setup sets up in each of its folders, as each agent's docs call one, answered yes in
    its entry at setting. default is the folder in the profile that the agent makes when it first
    runs; an extra one is named after it, such as ~/.claude-second, one for each account, and
    counts only when it holds one of marks, if the agent has any. variable names the folder a
    session of the agent uses.

    shared says every folder reads the same skills, as every Codex home reads ~/.agents/skills,
    so every folder's entry holds the same answer: the main folder's (see folder_rank). Only
    setup's code knows this, so once an agent reads skills per folder, nothing saved changes."""

    name: str
    folder: str
    account: str
    setting: str
    default: str
    variable: str
    marks: tuple[str, ...] = ()
    shared: bool = False

    @property
    def group(self) -> str:
        """The agent's group in local-settings.json, such as claudeCode, which names it in the
        list of recommended settings too."""
        return self.setting.split(".")[0]


CLAUDE_CODE = Agent(
    "Claude Code", "folder", "Claude", CLAUDE_FOLDERS, ".claude", "CLAUDE_CONFIG_DIR"
)
# A ~/.codex-* folder Codex has used holds its settings or its sign-in.
CODEX = Agent(
    "Codex",
    "home",
    "Codex",
    CODEX_HOMES,
    ".codex",
    "CODEX_HOME",
    ("config.toml", "auth.json"),
    shared=True,
)
# Adding an agent: if it reads a skills folder another agent here reads too, such as
# ~/.agents/skills, see AGENTS_SKILLS in setup.py first.
AGENTS = (CLAUDE_CODE, CODEX)
