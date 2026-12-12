"""Command line interface for ImportSleuth."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .analysis import compare_graphs, explain_impact
from .reports import (delta_json, delta_markdown, graph_json, impact_json,
                      impact_markdown, markdown_report, mermaid_report, top_json, top_report)
from .scanner import scan_project


def _add_scan_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--source-root", help="source tree relative to project root (default: src if present)")
    parser.add_argument("--ignore-dir", action="append", default=[], metavar="NAME",
                        help="directory name to skip; may be repeated")


def _scan(path: str, source_root: str | None, ignore_dirs: list[str]):
    return scan_project(path, source_root=source_root, ignore_dirs=set(ignore_dirs))


def _write(content: str, output: str | None) -> None:
    if output:
        Path(output).write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="importsleuth",
        description="Inspect Python imports without running the scanned code.")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="scan a project and report its local import graph")
    scan.add_argument("project")
    _add_scan_options(scan)
    scan.add_argument("--format", choices=("markdown", "json", "mermaid"), default="markdown")
    scan.add_argument("--output", help="write report to a UTF-8 file")
    top = commands.add_parser("top", help="rank modules by transitive change impact")
    top.add_argument("project")
    _add_scan_options(top)
    top.add_argument("--limit", type=int, default=10)
    top.add_argument("--format", choices=("markdown", "json"), default="markdown")
    top.add_argument("--output")
    explain = commands.add_parser("explain", help="show why a module affects other modules")
    explain.add_argument("project")
    explain.add_argument("module")
    _add_scan_options(explain)
    explain.add_argument("--format", choices=("markdown", "json"), default="markdown")
    explain.add_argument("--output")
    diff = commands.add_parser("diff", help="compare imports between two project snapshots")
    diff.add_argument("before")
    diff.add_argument("after")
    diff.add_argument("--source-root", help="source tree path used in both snapshots")
    diff.add_argument("--format", choices=("markdown", "json"), default="markdown")
    diff.add_argument("--output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "scan":
            graph = _scan(args.project, args.source_root, args.ignore_dir)
            content = {"markdown": markdown_report, "json": graph_json,
                       "mermaid": mermaid_report}[args.format](graph)
        elif args.command == "top":
            if args.limit < 1:
                parser.error("--limit must be at least 1")
            graph = _scan(args.project, args.source_root, args.ignore_dir)
            content = (top_report(graph, args.limit) if args.format == "markdown"
                       else top_json(graph, args.limit))
        elif args.command == "explain":
            graph = _scan(args.project, args.source_root, args.ignore_dir)
            impact = explain_impact(graph, args.module)
            content = impact_markdown(impact) if args.format == "markdown" else impact_json(impact)
        else:
            before = scan_project(args.before, source_root=args.source_root)
            after = scan_project(args.after, source_root=args.source_root)
            delta = compare_graphs(before, after)
            content = delta_markdown(delta) if args.format == "markdown" else delta_json(delta)
        _write(content, args.output)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"importsleuth: error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
