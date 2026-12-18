"""Command-line interface for commitlog."""

from __future__ import annotations

import argparse
import subprocess
import sys
from typing import Iterable, Optional

from . import __version__
from .core import generate


def _git_log(revision_range: str) -> Iterable[str]:
    """Yield commit subject lines from ``git log`` for the given range."""
    cmd = ["git", "log", "--pretty=format:%s"]
    if revision_range:
        cmd.append(revision_range)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "git log failed")
    return (line for line in proc.stdout.splitlines() if line.strip())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="commitlog",
        description="Generate a CHANGELOG from Conventional Commits.",
    )
    parser.add_argument(
        "revision_range",
        nargs="?",
        default="",
        help="git revision range, e.g. v0.2.0..HEAD (default: all history)",
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--version-label", dest="label", help="version heading for the release")
    parser.add_argument("--date", help="release date shown next to the version heading")
    parser.add_argument(
        "-o", "--output", help="write to a file instead of stdout"
    )
    parser.add_argument(
        "--stdin", action="store_true", help="read commit subjects from stdin instead of git log"
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.stdin:
        lines: Iterable[str] = (line for line in sys.stdin if line.strip())
    else:
        try:
            lines = _git_log(args.revision_range)
        except RuntimeError as exc:
            print(f"commitlog: error: {exc}", file=sys.stderr)
            return 1
        except FileNotFoundError:
            print("commitlog: error: git executable not found", file=sys.stderr)
            return 1

    result = generate(lines, version=args.label, date=args.date)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(result)
        print(f"Wrote {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
