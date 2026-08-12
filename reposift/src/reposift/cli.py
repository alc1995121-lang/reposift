"""Command-line interface for RepoSift."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import build_bundle, render_json, render_markdown


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reposift",
        description="Build compact, secret-safe repository context for AI coding agents.",
    )
    parser.add_argument("path", nargs="?", default=".", help="repository path (default: current directory)")
    parser.add_argument("-q", "--query", default="", help="task or question used to rank files")
    parser.add_argument("-b", "--budget", type=int, default=8_000, help="approximate token budget")
    parser.add_argument("--max-files", type=int, default=40, help="maximum files to include")
    parser.add_argument("--max-file-bytes", type=int, default=128_000, help="read limit per file")
    parser.add_argument("-f", "--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("-o", "--output", help="write to a file instead of stdout")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        bundle = build_bundle(
            args.path,
            query=args.query,
            token_budget=args.budget,
            max_files=args.max_files,
            max_file_bytes=args.max_file_bytes,
        )
        rendered = render_json(bundle) if args.format == "json" else render_markdown(bundle)
        if args.output:
            output = Path(args.output).expanduser()
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered, encoding="utf-8")
            print(
                f"Wrote {len(bundle.files)} files ({bundle.estimated_tokens} estimated tokens) "
                f"to {output}",
                file=sys.stderr,
            )
        else:
            sys.stdout.write(rendered)
    except (OSError, ValueError) as error:
        print(f"reposift: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
