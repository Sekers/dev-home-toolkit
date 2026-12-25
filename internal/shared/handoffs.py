"""What sync.py checks in a handoff before it commits one for the handoff skill: that each item this
change adds to To do or Bugs says who it's from, and that it pushes no item past the length at which
its details belong in a file of their own (decision 0114, "Whose idea an item is"). What was there
before is never reported: the skill's audit cleans that up."""

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

# The most words an item may have before its details move to a file of its own.
MOST_WORDS = 100
# The sections whose new items say who they're from.
SOURCED = ("To do", "Bugs")
# The sections whose long items move, by how each heading starts.
MOVING = (
    "Work in progress",
    "To do",
    "Bugs",
    "Waiting on others",
    "Private notes",
    "Needs a real system",
)
# How an item says who it's from, as the skill writes it: (the user), (agent, agreed), or (agent).
# Words after it count too, such as a date.
SOURCE = re.compile(r"\((?:the user|agent)\b")
# The line that starts an item. A line indented under it is part of it.
ITEM = re.compile(r"(?:[-*+]|\d+[.)])\s+")
# The pointer to the file that holds an item's details.
POINTER = re.compile(r"\(\[details\]\([^)]*\)\)")
# An item filed as a GitHub issue, whose exact text the user approved.
FILED = "GitHub issue [#"


@dataclass(frozen=True)
class Item:
    """One item: its section's heading, and its text on one line, without its bullet or number."""

    section: str
    text: str

    @property
    def words(self) -> int:
        return len(POINTER.sub("", self.text).split())

    @property
    def moved(self) -> bool:
        return POINTER.search(self.text) is not None

    @property
    def opening(self) -> str:
        """Its first five words, which stay the same while the item does: other items refer to it
        by them."""
        return " ".join(re.findall(r"\w+", self.text.lower())[:5])

    @property
    def label(self) -> str:
        """Its first words, to name it in a line."""
        words = POINTER.sub("", self.text).split()
        return " ".join(words[:8]) + ("..." if len(words) > 8 else "")


@dataclass(frozen=True)
class Findings:
    """What a change has to fix before it's committed."""

    unsourced: list[Item]
    too_long: list[Item]


def read_items(text: str) -> list[Item]:
    """Every item under a heading, in order. An item ends at the next one, at a heading, or at a
    paragraph that isn't indented under it."""
    section = ""
    found: list[tuple[str, list[str]]] = []
    inside = False
    blank = True
    for line in text.splitlines():
        if line.startswith("#"):
            if line.startswith("## "):
                section = line[3:].strip()
            inside = False
        elif start := ITEM.match(line):
            found.append((section, [line[start.end() :]]))
            inside = True
        elif inside and line.strip():
            if blank and not line[0].isspace():
                inside = False
            else:
                found[-1][1].append(line)
        blank = not line.strip()
    return [Item(name, " ".join(" ".join(lines).split())) for name, lines in found]


def shared_words(one: Item, other: Item) -> float:
    """How much of all the words two items have is in both, from 0 to 1."""
    words, others = set(one.text.lower().split()), set(other.text.lower().split())
    return len(words & others) / max(1, len(words | others))


def pair_up(after: list[Item], before: list[Item]) -> list[Item | None]:
    """For each item, the same one before the change, or None for a new one: the one with the same
    text, or else one that starts with the same words, or else one that shares at least half its
    words, as when an item is reworded. Each earlier item is used once, so a new item that starts
    as an old one does is still new."""
    left = list(before)
    pairs: list[Item | None] = [None] * len(after)
    ways: tuple[Callable[[Item, Item], bool], ...] = (
        lambda item, old: item.text == old.text,
        lambda item, old: item.opening == old.opening,
        lambda item, old: shared_words(item, old) >= 0.5,
    )
    for same in ways:
        for index, item in enumerate(after):
            if pairs[index] is None:
                found = [old for old in left if same(item, old)]
                if found:
                    closest = max(found, key=lambda old: shared_words(item, old))
                    pairs[index] = closest
                    left.remove(closest)
    return pairs


def check(after: str, before: Iterable[str]) -> Findings:
    """What a change to a handoff has to fix, given its text now, and its text in the last commit,
    or that of each handoff it was made from, as when one moves to a new path."""
    old = [item for text in before for item in read_items(text)]
    findings = Findings([], [])
    items = read_items(after)
    for item, was in zip(items, pair_up(items, old), strict=True):
        if (
            was is None
            and item.section in SOURCED
            and not SOURCE.search(item.text)
            and not item.text.startswith(FILED)
        ):
            findings.unsourced.append(item)
        if (
            item.words > MOST_WORDS
            and not item.moved
            and item.section.startswith(MOVING)
            and (was is None or was.words <= MOST_WORDS)
        ):
            findings.too_long.append(item)
    return findings
