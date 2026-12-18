"""commitlog - generate clean CHANGELOGs from Conventional Commits.

A zero-dependency library and CLI that turns raw Git history into a
human-readable, semantically grouped CHANGELOG.

>>> from commitlog.core import parse_commit, render_changelog
>>> c = parse_commit("feat(cli): add --since flag")
>>> c.type, c.scope, c.description
('feat', 'cli', 'add --since flag')
"""

from .core import (
    ChangeEntry,
    ConventionalCommit,
    parse_commit,
    parse_commits,
    group_commits,
    render_changelog,
    generate,
)

__all__ = [
    "ChangeEntry",
    "ConventionalCommit",
    "parse_commit",
    "parse_commits",
    "group_commits",
    "render_changelog",
    "generate",
]

__version__ = "0.3.0"
