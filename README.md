# commitlog

Generate clean, human-readable CHANGELOGs from [Conventional Commits](https://www.conventionalcommits.org/).

Zero dependencies. Works as a CLI and as a Python library. Reads straight from `git log` — no config files, no plugins, no setup.

## Why

Writing release notes by hand is tedious and error-prone. `commitlog` turns the commit subjects you already write into a structured changelog, grouped by type, with breaking changes surfaced at the top.

- **Zero dependencies** — pure Python standard library, nothing to install alongside it.
- **Conventional Commits aware** — understands `type(scope)!: description`.
- **Breaking changes first** — both `feat!:` and `BREAKING CHANGE` are detected and highlighted.
- **Library + CLI** — use it in a release script or from the shell.

## Install

```console
pip install commitlog
```

Or from source:

```console
pip install .
```

## Usage

Generate a changelog for all history:

```console
commitlog
```

Generate for a specific release range, with a version heading:

```console
commitlog v0.2.0..HEAD --version-label 0.3.0 --date 2026-12-18
```

Write to a file:

```console
commitlog v0.2.0..HEAD -v 0.3.0 -o CHANGELOG.md
```

Pipe commit subjects from another source:

```console
git log --pretty=format:%s | commitlog --stdin
```

### Example output

Given these commits:

```
feat(cli): add --version-label flag
fix: handle empty git output
feat!: drop Python 3.8 support
docs: clarify install steps
```

`commitlog` produces:

```markdown
## [0.3.0] - 2026-12-18

### BREAKING CHANGES

- **[BREAKING]** drop Python 3.8 support

### Features

- **cli:** add --version-label flag

### Bug Fixes

- handle empty git output

### Documentation

- clarify install steps
```

## Library usage

```python
from commitlog import generate

lines = [
    "feat(api): add pagination",
    "fix: correct off-by-one",
]

print(generate(lines, version="1.1.0", date="2026-12-18"))
```

Lower-level building blocks (`parse_commit`, `parse_commits`, `group_commits`, `render_changelog`) are also public.

## Recognized commit types

`feat`, `fix`, `perf`, `refactor`, `docs`, `style`, `test`, `build`, `ci`, `chore`. Unknown types are grouped under a title derived from the type name, so nothing is silently dropped.

## Development

```console
pip install -e '.[test]'
pytest -q
```

## License

MIT — see [LICENSE](LICENSE).


## CI

The GitHub Actions matrix (Python 3.9-3.12) config lives at `.github/ci.yml`.
To activate it, move the file to `.github/workflows/ci.yml` (a fine-grained
PAT cannot write to `workflows/` directly). It runs `pytest` on push and PR.
