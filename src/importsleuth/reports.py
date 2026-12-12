"""Text and JSON reports for ImportSleuth analysis results."""

from __future__ import annotations

import json
from dataclasses import asdict

from .analysis import find_cycles, module_metrics
from .models import GraphDelta, ImpactReport, ProjectGraph


def graph_json(graph: ProjectGraph) -> str:
    return json.dumps(asdict(graph), indent=2, ensure_ascii=False)


def impact_json(report: ImpactReport) -> str:
    return json.dumps(asdict(report), indent=2, ensure_ascii=False)


def delta_json(delta: GraphDelta) -> str:
    return json.dumps(asdict(delta), indent=2, ensure_ascii=False)


def markdown_report(graph: ProjectGraph) -> str:
    metrics = module_metrics(graph)
    cycles = find_cycles(graph)
    lines = ["# ImportSleuth scan", "", f"- Project: `{graph.project_root}`",
             f"- Source root: `{graph.source_root}`", f"- Python modules: {len(graph.modules)}",
             f"- Local import edges: {len(graph.dependencies)}", f"- Cycles: {len(cycles)}",
             f"- Scan issues: {len(graph.issues)}", "", "## Highest change impact", "",
             "| Module | Imported by | Blast radius | Imports | Lines |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for item in sorted(metrics, key=lambda value: (-value.blast_radius, -value.imported_by,
                                                    value.name))[:10]:
        lines.append(f"| `{item.name}` | {item.imported_by} | {item.blast_radius} | "
                     f"{item.imports} | {item.lines} |")
    lines.extend(["", "## Import cycles", ""])
    if cycles:
        lines.extend(f"- " + " → ".join(f"`{name}`" for name in cycle) for cycle in cycles)
    else:
        lines.append("No local import cycles were found.")
    lines.extend(["", "## Scan issues", ""])
    if graph.issues:
        for issue in graph.issues:
            lines.append(f"- `{issue.path}:{issue.line}` **{issue.kind}** — {issue.message}")
    else:
        lines.append("No syntax or local import resolution issues were found.")
    lines.append("")
    return "\n".join(lines)


def top_report(graph: ProjectGraph, limit: int = 10) -> str:
    metrics = sorted(module_metrics(graph), key=lambda value:
                     (-value.blast_radius, -value.imported_by, value.name))[:limit]
    lines = ["| Module | Direct dependents | Transitive dependents | Imports | Lines |",
             "| --- | ---: | ---: | ---: | ---: |"]
    lines.extend(f"| `{item.name}` | {item.imported_by} | {item.blast_radius} | "
                 f"{item.imports} | {item.lines} |" for item in metrics)
    return "\n".join(lines) + "\n"


def top_json(graph: ProjectGraph, limit: int = 10) -> str:
    metrics = sorted(module_metrics(graph), key=lambda value:
                     (-value.blast_radius, -value.imported_by, value.name))[:limit]
    return json.dumps([asdict(item) for item in metrics], indent=2, ensure_ascii=False)


def impact_markdown(report: ImpactReport) -> str:
    lines = [f"# Change impact: `{report.target}`", "", "## Direct dependents", ""]
    lines.extend(f"- `{name}`" for name in report.direct_dependents)
    if not report.direct_dependents:
        lines.append("No local modules import this module.")
    lines.extend(["", "## Transitive dependents", ""])
    lines.extend(f"- `{entry.module}` (distance {entry.distance}): "
                 + " → ".join(f"`{part}`" for part in entry.path)
                 for entry in report.transitive_dependents)
    if not report.transitive_dependents:
        lines.append("No transitive dependents were found.")
    return "\n".join(lines) + "\n"


def delta_markdown(delta: GraphDelta) -> str:
    sections = [("Modules added", delta.added_modules), ("Modules removed", delta.removed_modules),
                ("Import edges added", delta.added_edges), ("Import edges removed", delta.removed_edges),
                ("New cycles", delta.new_cycles), ("Resolved cycles", delta.resolved_cycles)]
    lines = ["# Import graph comparison", "", f"- Before: `{delta.before_root}`",
             f"- After: `{delta.after_root}`"]
    for title, values in sections:
        lines.extend(["", f"## {title}", ""])
        lines.extend("- " + (" → ".join(f"`{part}`" for part in value)
                             if isinstance(value, tuple) else f"`{value}`") for value in values)
        if not values:
            lines.append("No changes.")
    return "\n".join(lines) + "\n"


def mermaid_report(graph: ProjectGraph) -> str:
    lines = ["graph LR"]
    ids = {module.name: f"module_{index}" for index, module in enumerate(graph.modules)}
    for module in graph.modules:
        label = module.name.replace('"', "'")
        lines.append(f'  {ids[module.name]}["{label}"]')
    for edge in graph.dependencies:
        lines.append(f"  {ids[edge.source]} --> {ids[edge.target]}")
    return "\n".join(lines) + "\n"
