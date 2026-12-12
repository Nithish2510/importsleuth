"""Graph algorithms for cycles, module health metrics, and change impact."""

from __future__ import annotations

from collections import deque

from .models import GraphDelta, ImpactEntry, ImpactReport, ModuleMetrics, ProjectGraph


def _adjacency(graph: ProjectGraph) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    names = {module.name for module in graph.modules}
    forward = {name: set() for name in names}
    reverse = {name: set() for name in names}
    for edge in graph.dependencies:
        if edge.source in names and edge.target in names:
            forward[edge.source].add(edge.target)
            reverse[edge.target].add(edge.source)
    return forward, reverse


def find_cycles(graph: ProjectGraph) -> tuple[tuple[str, ...], ...]:
    """Return strongly connected components that represent import cycles."""
    forward, reverse = _adjacency(graph)
    visited: set[str] = set()
    finished: list[str] = []
    for start in sorted(forward):
        if start in visited:
            continue
        stack: list[tuple[str, bool]] = [(start, False)]
        while stack:
            node, expanded = stack.pop()
            if expanded:
                finished.append(node)
                continue
            if node in visited:
                continue
            visited.add(node)
            stack.append((node, True))
            for neighbor in sorted(forward[node], reverse=True):
                if neighbor not in visited:
                    stack.append((neighbor, False))

    visited.clear()
    cycles: list[tuple[str, ...]] = []
    for start in reversed(finished):
        if start in visited:
            continue
        component: list[str] = []
        stack = [start]
        visited.add(start)
        while stack:
            node = stack.pop()
            component.append(node)
            for neighbor in sorted(reverse[node], reverse=True):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        if len(component) > 1 or start in forward[start]:
            cycles.append(tuple(sorted(component)))
    return tuple(sorted(cycles))


def module_metrics(graph: ProjectGraph) -> tuple[ModuleMetrics, ...]:
    """Measure direct links and the number of modules transitively affected."""
    forward, reverse = _adjacency(graph)
    modules = {module.name: module for module in graph.modules}
    result: list[ModuleMetrics] = []
    for name in sorted(modules):
        seen: set[str] = set()
        queue = deque(reverse[name])
        while queue:
            dependent = queue.popleft()
            if dependent == name or dependent in seen:
                continue
            seen.add(dependent)
            queue.extend(reverse[dependent])
        module = modules[name]
        result.append(ModuleMetrics(name, module.path, len(forward[name]),
                                    len(reverse[name]), len(seen), module.line_count))
    return tuple(result)


def explain_impact(graph: ProjectGraph, target: str) -> ImpactReport:
    """Explain every direct and transitive local importer of ``target``."""
    forward, reverse = _adjacency(graph)
    if target not in forward:
        choices = ", ".join(sorted(forward)) or "(no modules found)"
        raise ValueError(f"unknown module {target!r}. Available modules: {choices}")
    direct = tuple(sorted(reverse[target]))
    queue = deque((name, 1, (name, target)) for name in direct)
    best: dict[str, ImpactEntry] = {}
    while queue:
        current, distance, path = queue.popleft()
        previous = best.get(current)
        if previous is not None and previous.distance <= distance:
            continue
        best[current] = ImpactEntry(current, distance, path)
        for parent in sorted(reverse[current]):
            if parent != target and parent not in path:
                queue.append((parent, distance + 1, (parent, *path)))
    entries = tuple(sorted(best.values(), key=lambda entry:
                         (entry.distance, entry.module)))
    return ImpactReport(target, direct, entries)


def compare_graphs(before: ProjectGraph, after: ProjectGraph) -> GraphDelta:
    """Compare module and dependency sets between two source snapshots."""
    before_modules = {module.name for module in before.modules}
    after_modules = {module.name for module in after.modules}
    before_edges = {(edge.source, edge.target) for edge in before.dependencies}
    after_edges = {(edge.source, edge.target) for edge in after.dependencies}
    old_cycles, new_cycles = set(find_cycles(before)), set(find_cycles(after))
    return GraphDelta(
        before.project_root, after.project_root,
        tuple(sorted(after_modules - before_modules)),
        tuple(sorted(before_modules - after_modules)),
        tuple(sorted(after_edges - before_edges)),
        tuple(sorted(before_edges - after_edges)),
        tuple(sorted(new_cycles - old_cycles)),
        tuple(sorted(old_cycles - new_cycles)),
    )
