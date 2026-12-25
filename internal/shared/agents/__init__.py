"""The agents setup sets up, one entry each in AGENTS: how each names its folders, where they are,
where it reads skills, and how setup saves the answers about them. Each agent's own code is in a
module beside this file, such as codex.py (decision 0100, "Kind first"). Setup goes through AGENTS
and does the same for each, and calls the agent's module, through code_for, where agents differ.

Adding an agent takes its entry in AGENTS, a module with what AgentCode lists, that module in
code_for, and its tests (decision 0073, "Agents added later").

settings.py loads this file, so loading it loads no agent's module: those load settings.py."""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Collection, Mapping, Sequence

    from ..recommended_settings import Current
    from ..settings_files import SettingsCheck, SettingsFile
    from ..setup import Setup

    class AgentCode(Protocol):
        """What each agent's module has, which mypy checks. run is the run of setup that asks,
        and content_root is dev-home's folder."""

        # The rules file setup writes in each of the agent's folders, by its path there.
        RULES_FILE: str
        # The agent's settings file, by its name in each of its folders.
        SETTINGS_FILE: str
        # What the line saying setup wrote or removed one of agent_files adds, or "".
        LOAD_ADVICE: str

        def yes_does(self, run: Setup, folders: Sequence[Path], /) -> str:
            """What a yes to setting up these folders does, and a no, said before the question:
            the change setup also makes in each folder's settings file, which the yes approves
            (see Setup.repair_setting), and its removal, which the no approves, included."""

        def agent_files(
            self, run: Setup, commands: Sequence[tuple[str, ...]], /
        ) -> Mapping[Path, bytes]:
            """Each file only this agent gets, by its path in each of its folders set up, such as
            one that pre-approves commands, the ones dev-home-toolkit's skills do, for an agent
            that can't read them from a skill (see generated.approved_commands)."""

        def rules_problem(self, folder: Path, /) -> str:
            """Why the agent doesn't read the rules file setup writes in a folder set up, as a
            PROBLEM line says it, or ""."""

        def check_settings(self, run: Setup, folder: Path, content_root: str, /) -> SettingsCheck:
            """What a folder set up needs in its settings file."""

        def changes_to_remove(
            self, run: Setup, folder: Path, content_root: str, /
        ) -> SettingsCheck | None:
            """What a folder answered no needs in its settings file: what a yes added there,
            taken back out. None when there's nothing to take out."""

    class RecommendedCode(AgentCode, Protocol):
        """What the module of an agent with recommended settings has besides (decision 0032)."""

        # Where a person changes such a setting themselves, such as "Claude Code's /config".
        CHANGED_IN: str

        def current_values(
            self,
            run: Setup,
            folder: Path,
            ids: Collection[str] | None = None,
            file: SettingsFile | None = None,
            /,
        ) -> tuple[dict[str, Current], str]:
            """Each recommended setting as a folder has it now, by its id, or only those in ids,
            from its settings file, as file has it when the caller read it already. None, with
            why, when setup won't rewrite the file, so a yes couldn't be written."""


# Where each agent's folders are in local-settings.json (see FOLDER_SETTINGS in settings.py).
CLAUDE_FOLDERS = "claudeCode.folders"
CODEX_HOMES = "codex.homes"


@dataclass(frozen=True)
class Agent:
    """An agent setup sets up in each of its folders, as each agent's docs call one, answered yes in
    its entry at setting. id names it in a skill's supportedOn and in dev-home's rules/. default is
    the folder in the profile that the agent makes when it first runs; an extra one is named after
    it, such as ~/.claude-second, one for each account, and counts only when it holds one of marks,
    if the agent has any. variable names the folder a session of the agent uses.

    skills is where it reads skills, by its path in each of its folders, or in the profile folder
    for a shared agent. shared says every folder reads the same skills, as every Codex home reads
    ~/.agents/skills, so every folder's entry holds the same answer: the main folder's (see
    folder_rank). Only setup's code knows this, so once an agent reads skills per folder, nothing
    saved changes.

    command is what a person types before a skill's name to run it, such as the / of /handoff (see
    generated.command_forms)."""

    id: str
    name: str
    folder: str
    account: str
    setting: str
    default: str
    variable: str
    skills: str
    marks: tuple[str, ...] = ()
    shared: bool = False
    command: str = "/"

    @property
    def group(self) -> str:
        """The agent's group in local-settings.json, such as claudeCode, which names it in the
        list of recommended settings too."""
        return self.setting.split(".")[0]

    def skills_folder(self, folder: Path, home: Path) -> Path:
        """The skills folder that one of its folders reads, home being the profile folder."""
        return (home if self.shared else folder) / self.skills


CLAUDE_CODE = Agent(
    "claude-code",
    "Claude Code",
    "folder",
    "Claude",
    CLAUDE_FOLDERS,
    ".claude",
    "CLAUDE_CONFIG_DIR",
    "skills",
)
# A ~/.codex-* folder Codex has used holds its settings or its sign-in.
CODEX = Agent(
    "codex",
    "Codex",
    "home",
    "Codex",
    CODEX_HOMES,
    ".codex",
    "CODEX_HOME",
    ".agents/skills",
    ("config.toml", "auth.json"),
    shared=True,
    command="$",
)
# Other agents read ~/.agents/skills too, such as GitHub Copilot, Gemini CLI, and Cursor (their
# docs, read 2026-10-16). Setup links the skills into such a folder while any agent here that reads
# it is answered yes, and removes its links once every one is answered no. A no to one of them
# can't hide the skills from it while another is answered yes, so its yes_does says that it shares
# the folder (decision 0054, "Removing what setup set up").
AGENTS = (CLAUDE_CODE, CODEX)


def code_for(agent: Agent) -> "AgentCode":
    """An agent's module. They're loaded only here, since they load settings.py."""
    from . import claude_code, codex

    modules: dict[str, AgentCode] = {CLAUDE_CODE.id: claude_code, CODEX.id: codex}
    return modules[agent.id]


def recommended_code_for(agent: Agent) -> "RecommendedCode":
    """The module of an agent with recommended settings (see recommended_settings.agents_with)."""
    from . import claude_code

    modules: dict[str, RecommendedCode] = {CLAUDE_CODE.id: claude_code}
    return modules[agent.id]
