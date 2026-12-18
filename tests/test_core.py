import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from commitlog.core import (
    parse_commit,
    parse_commits,
    group_commits,
    render_changelog,
    generate,
)


def test_parse_basic():
    c = parse_commit("feat(cli): add --since flag")
    assert c is not None
    assert c.type == "feat"
    assert c.scope == "cli"
    assert c.description == "add --since flag"
    assert not c.breaking


def test_parse_breaking():
    c = parse_commit("feat!: drop python 3.8")
    assert c is not None
    assert c.breaking
    assert c.is_breaking


def test_parse_plain_without_scope():
    c = parse_commit("fix: handle empty input")
    assert c is not None
    assert c.scope is None
    assert c.type == "fix"


def test_parse_invalid():
    assert parse_commit("random commit message") is None
    assert parse_commit("not a commit: but colon") is None


def test_parse_commits_skips_invalid():
    commits = parse_commits([
        "feat: add thing",
        "merge branch 'main'",
        "fix: patch thing",
    ])
    assert len(commits) == 2


def test_grouping_order():
    commits = parse_commits([
        "docs: update readme",
        "feat: one",
        "fix: two",
        "chore: bump deps",
    ])
    groups = group_commits(commits)
    titles = [g.title for g in groups]
    assert titles.index("Features") < titles.index("Bug Fixes")
    assert titles.index("Bug Fixes") < titles.index("Documentation")
    assert titles.index("Documentation") < titles.index("Chores")


def test_breaking_group_first():
    commits = parse_commits([
        "feat: normal feature",
        "fix!: breaking fix",
    ])
    groups = group_commits(commits)
    assert groups[0].title == "BREAKING CHANGES"


def test_render_contains_bullets():
    out = generate(["feat(api): add endpoint", "fix: typo"])
    assert "### Features" in out
    assert "**api:** add endpoint" in out
    assert "### Bug Fixes" in out
    assert "- typo" in out


def test_render_version_header():
    out = generate(["feat: x"], version="0.3.0", date="2026-12-18")
    assert out.startswith("## [0.3.0] - 2026-12-18")


def test_render_empty():
    out = generate(["not conventional"])
    assert "No conventional commits" in out


def test_breaking_marker_in_render():
    out = generate(["feat!: remove legacy api"])
    assert "**[BREAKING]**" in out
