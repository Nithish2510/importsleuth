"""Data objects for static scans, graph analysis, and impact reports."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Module:
    name: str
    path: str
    line_count: int


@dataclass(frozen=True)
class Dependency:
    source: str
    target: str
    path: str
    line: int
    statement: str
    relative: bool = False


@dataclass(frozen=True)
class ScanIssue:
    path: str
    line: int
    kind: str
    message: str


@dataclass(frozen=True)
class ProjectGraph:
    project_root: str
    source_root: str
    modules: tuple[Module, ...]
    dependencies: tuple[Dependency, ...]
    issues: tuple[ScanIssue, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class ModuleMetrics:
    name: str
    path: str
    imports: int
    imported_by: int
    blast_radius: int
    lines: int


@dataclass(frozen=True)
class ImpactEntry:
    module: str
    distance: int
    path: tuple[str, ...]


@dataclass(frozen=True)
class ImpactReport:
    target: str
    direct_dependents: tuple[str, ...]
    transitive_dependents: tuple[ImpactEntry, ...]


@dataclass(frozen=True)
class GraphDelta:
    before_root: str
    after_root: str
    added_modules: tuple[str, ...]
    removed_modules: tuple[str, ...]
    added_edges: tuple[tuple[str, str], ...]
    removed_edges: tuple[tuple[str, str], ...]
    new_cycles: tuple[tuple[str, ...], ...]
    resolved_cycles: tuple[tuple[str, ...], ...]
