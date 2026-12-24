"""The table of hosts (decision 0086, "dev-home's host"): the lines about dev-home's host take its
name from there, so a host added later needs none of them changed. test_setup_questions.py checks
cloning and creating a dev-home, through GitHub's module and a made-up host's."""

import ast
from pathlib import Path

import pytest

from helpers import REPO_ROOT

SHARED = REPO_ROOT / "internal" / "shared"
# dev-home-toolkit's own repo is on GitHub whatever host dev-home is on, so what's about its updates
# names GitHub.
ABOUT_UPDATES = "Check GitHub for dev-home-toolkit updates every how many hours (0 for every sync)"


def texts(path: Path) -> list[str]:
    """Each string in a module's code, apart from its docstrings."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    kinds = (ast.Module, ast.ClassDef, ast.FunctionDef)
    docs = {
        id(node.body[0].value)
        for node in ast.walk(tree)
        if isinstance(node, kinds) and node.body and isinstance(node.body[0], ast.Expr)
    }
    return [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs
    ]


@pytest.mark.parametrize("module", ["sync.py", "setup.py", "configure.py", "agents/codex.py"])
def test_lines_about_dev_homes_host_take_its_name_from_the_table(module: str) -> None:
    found = [text for text in texts(SHARED / module) if "GitHub" in text and text != ABOUT_UPDATES]
    assert found == []
