"""Parse Python source with ``ast`` and resolve imports within a project tree.

ImportSleuth never imports or executes the scanned modules. It parses syntax
only and reports local module edges that can be resolved from source files.
"""

from __future__ import annotations

import ast
from pathlib import Path

from .models import Dependency, Module, ProjectGraph, ScanIssue


DEFAULT_IGNORES = {".git", ".hg", ".svn", ".venv", "venv", "__pycache__",
                   ".tox", ".mypy_cache", ".pytest_cache", "build", "dist", "node_modules"}


def _module_name(path: Path, source_root: Path) -> str:
    relative = path.relative_to(source_root)
    if relative.name == "__init__.py":
        parts = relative.parts[:-1]
    else:
        parts = (*relative.parts[:-1], relative.stem)
    return ".".join(parts) if parts else path.parent.name


def _package_for(module_name: str, path: Path) -> str:
    return module_name if path.name == "__init__.py" else module_name.rpartition(".")[0]


def _absolute_name(package: str, imported: str | None, level: int) -> str | None:
    if level == 0:
        return imported or ""
    package_parts = package.split(".") if package else []
    keep = len(package_parts) - level + 1
    if keep <= 0:
        return None
    base = package_parts[:keep]
    if imported:
        base.extend(imported.split("."))
    return ".".join(base)


def _ancestors(name: str) -> tuple[str, ...]:
    parts = name.split(".")
    return tuple(".".join(parts[:i]) for i in range(1, len(parts) + 1))


def scan_project(project: str | Path, *, source_root: str | Path | None = None,
                 ignore_dirs: set[str] | None = None) -> ProjectGraph:
    root = Path(project).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"project directory does not exist: {root}")
    if source_root is None:
        candidate = root / "src"
        source = candidate if candidate.is_dir() else root
    else:
        candidate = Path(source_root)
        source = candidate.resolve() if candidate.is_absolute() else (root / candidate).resolve()
    if not source.is_dir():
        raise ValueError(f"source root does not exist: {source}")
    try:
        source.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"source root must be inside the project directory: {source}") from exc
    ignored = DEFAULT_IGNORES | (ignore_dirs or set())
    files = sorted(path for path in source.rglob("*.py")
                   if not any(part in ignored for part in path.relative_to(source).parts))
    module_paths: dict[str, Path] = {}
    issues: list[ScanIssue] = []
    for path in files:
        name = _module_name(path, source)
        if name in module_paths:
            relative = path.relative_to(root).as_posix()
            issues.append(ScanIssue(relative, 1, "duplicate-module",
                                    f"module name {name!r} maps to more than one file"))
            continue
        module_paths[name] = path
    names = set(module_paths)
    local_roots = {name.split(".", 1)[0] for name in names}
    modules = [Module(name, path.relative_to(root).as_posix(),
                      len(path.read_text(encoding="utf-8", errors="replace").splitlines()))
               for name, path in sorted(module_paths.items())]
    dependencies: dict[tuple[str, str, int, str], Dependency] = {}

    for module_name, path in sorted(module_paths.items()):
        relative_path = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            issues.append(ScanIssue(relative_path, 1, "encoding", f"source is not UTF-8: {exc}"))
            continue
        try:
            tree = ast.parse(text, filename=relative_path)
        except SyntaxError as exc:
            issues.append(ScanIssue(relative_path, exc.lineno or 1, "syntax", exc.msg))
            continue
        package = _package_for(module_name, path)
        import_nodes = sorted((node for node in ast.walk(tree)
                               if isinstance(node, (ast.Import, ast.ImportFrom))),
                              key=lambda node: (getattr(node, "lineno", 0),
                                                getattr(node, "col_offset", 0)))
        for node in import_nodes:
            statement = ast.get_source_segment(text, node) or ""
            candidates: set[str] = set()
            relative = isinstance(node, ast.ImportFrom) and node.level > 0
            if isinstance(node, ast.Import):
                for alias in node.names:
                    candidates.update(name for name in _ancestors(alias.name) if name in names)
                    resolves_to_module_or_namespace = any(
                        name == alias.name or name.startswith(alias.name + ".") for name in names
                    )
                    if not resolves_to_module_or_namespace and alias.name.split(".", 1)[0] in local_roots:
                        issues.append(ScanIssue(relative_path, node.lineno, "unresolved-import",
                            f"cannot resolve local import {alias.name!r}"))
            else:
                base = _absolute_name(package, node.module, node.level)
                if base is None:
                    issues.append(ScanIssue(relative_path, node.lineno, "invalid-relative-import",
                        f"relative import {statement!r} climbs above the source package"))
                else:
                    if base and base in names:
                        candidates.add(base)
                    for alias in node.names:
                        if alias.name == "*":
                            continue
                        child = f"{base}.{alias.name}" if base else alias.name
                        if child in names:
                            candidates.add(child)
                    if not candidates and base:
                        local_like = relative or base.split(".", 1)[0] in local_roots
                        if local_like:
                            issues.append(ScanIssue(relative_path, node.lineno, "unresolved-import",
                                f"cannot resolve local import {base!r}"))
            for target in sorted(candidates):
                if target == module_name:
                    continue
                key = (module_name, target, node.lineno, statement)
                dependencies[key] = Dependency(module_name, target, relative_path,
                                               node.lineno, statement, relative)

    return ProjectGraph(str(root), str(source), tuple(modules),
                        tuple(sorted(dependencies.values(), key=lambda edge:
                            (edge.source, edge.target, edge.line, edge.statement))),
                        tuple(sorted(issues, key=lambda issue:
                            (issue.path, issue.line, issue.kind, issue.message))))
