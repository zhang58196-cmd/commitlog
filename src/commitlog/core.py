"""Core parsing and rendering logic for commitlog.

Zero third-party dependencies. Pure Python 3.9+.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, Optional

# Conventional Commits: type(scope)!: description
_COMMIT_RE = re.compile(
    r"^(?P<type>[a-zA-Z]+)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?:"
    r"\s+(?P<description>.+)$"
)

# Order in which sections are rendered, and their human-friendly titles.
SECTIONS = [
    ("feat", "Features"),
    ("fix", "Bug Fixes"),
    ("perf", "Performance Improvements"),
    ("refactor", "Code Refactoring"),
    ("docs", "Documentation"),
    ("style", "Styles"),
    ("test", "Tests"),
    ("build", "Build System"),
    ("ci", "Continuous Integration"),
    ("chore", "Chores"),
]
_SECTION_TITLES = dict(SECTIONS)


@dataclass(frozen=True)
class ConventionalCommit:
    """A parsed Conventional Commit line."""

    type: str
    scope: Optional[str]
    description: str
    breaking: bool = False
    raw: str = ""

    @property
    def is_breaking(self) -> bool:
        return self.breaking or "BREAKING CHANGE" in self.description


@dataclass
class ChangeEntry:
    """A single rendered bullet in the changelog."""

    commit: ConventionalCommit

    def render(self) -> str:
        scope = f"**{self.commit.scope}:** " if self.commit.scope else ""
        marker = "**[BREAKING]** " if self.commit.is_breaking else ""
        return f"- {marker}{scope}{self.commit.description}"


@dataclass
class CommitGroup:
    """Commits grouped under one section heading."""

    title: str
    entries: list[ChangeEntry] = field(default_factory=list)


def parse_commit(line: str) -> Optional[ConventionalCommit]:
    """Parse a single commit subject line.

    Returns ``None`` if the line does not follow Conventional Commits.
    """
    match = _COMMIT_RE.match(line.strip())
    if not match:
        return None
    return ConventionalCommit(
        type=match.group("type").lower(),
        scope=match.group("scope"),
        description=match.group("description").strip(),
        breaking=bool(match.group("breaking")),
        raw=line.strip(),
    )


def parse_commits(lines: Iterable[str]) -> list[ConventionalCommit]:
    """Parse many commit lines, skipping non-conforming ones."""
    parsed = []
    for line in lines:
        commit = parse_commit(line)
        if commit is not None:
            parsed.append(commit)
    return parsed


def group_commits(commits: Iterable[ConventionalCommit]) -> list[CommitGroup]:
    """Group commits into ordered sections by their type."""
    buckets: dict[str, list[ChangeEntry]] = {key: [] for key, _ in SECTIONS}
    breaking: list[ChangeEntry] = []

    for commit in commits:
        entry = ChangeEntry(commit)
        if commit.is_breaking:
            # Breaking changes are surfaced once, at the top; do not repeat
            # them inside their regular type section.
            breaking.append(entry)
            continue
        bucket = buckets.get(commit.type)
        if bucket is None:
            bucket = buckets.setdefault(commit.type, commit.type.title())
        bucket.append(entry)

    groups: list[CommitGroup] = []
    if breaking:
        groups.append(CommitGroup("BREAKING CHANGES", breaking))

    # Known sections first in canonical order, then any custom types.
    known = {key for key, _ in SECTIONS}
    for key, title in SECTIONS:
        if buckets.get(key):
            groups.append(CommitGroup(title, buckets[key]))
    for key, entries in buckets.items():
        if key not in known and entries:
            groups.append(CommitGroup(key.title(), entries))

    return groups


def render_changelog(
    commits: Iterable[ConventionalCommit],
    version: Optional[str] = None,
    date: Optional[str] = None,
) -> str:
    """Render grouped commits into a Markdown changelog fragment."""
    groups = group_commits(commits)
    out: list[str] = []

    if version:
        heading = f"## [{version}]"
        if date:
            heading += f" - {date}"
        out.append(heading)
        out.append("")

    if not groups:
        out.append("_No conventional commits found._")
        return "\n".join(out) + "\n"

    for group in groups:
        out.append(f"### {group.title}")
        out.append("")
        for entry in group.entries:
            out.append(entry.render())
        out.append("")

    return "\n".join(out).rstrip() + "\n"


def generate(
    lines: Iterable[str],
    version: Optional[str] = None,
    date: Optional[str] = None,
) -> str:
    """Convenience function: parse raw lines and render a changelog."""
    return render_changelog(parse_commits(lines), version=version, date=date)
